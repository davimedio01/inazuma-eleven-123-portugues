#!/usr/bin/env python3
"""Instalador da tradução em português: aplica as diferenças sobre a tradução em espanhol v3.2.

Só usa a biblioteca padrão do Python 3.10 ou mais novo. Não contém dados do jogo: lê a pasta
"romfs" da v3.2 que o usuário já instalou e grava uma pasta nova. Os arquivos lidos não mudam.
Os vídeos são montados aqui mesmo, a partir da cópia japonesa do jogo (veja videos.py).
"""
import argparse
import hashlib
import json
import lzma
import os
import shutil
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import imagens
import videos

TITULO = '00040000000BB800'
AQUI = Path(__file__).resolve().parent
BLOCO = 1 << 22


class Erro(Exception):
    """Problema que o usuário pode resolver; a mensagem é mostrada sem rastreamento."""


# --- formato das diferenças -------------------------------------------------------------------

def le_num(b, p):
    """Inteiro de tamanho variável (7 bits por byte)."""
    v = d = 0
    while True:
        x = b[p]
        p += 1
        v |= (x & 127) << d
        if x < 128:
            return v, p
        d += 7


def abre_lz(b, tipo):
    """Descomprime SSZL ('S') ou LZ10 ('L'). Devolve (dados, esqueleto, bytes usados).

    O esqueleto é a sequência de instruções do compressor sem nenhum byte literal.
    """
    out = bytearray()
    if tipo == 'S':
        total = struct.unpack_from('<I', b, 12)[0]
        p, esq = 16, bytearray(b[:16])
    else:
        total = b[1] | b[2] << 8 | b[3] << 16
        p, esq = 4, bytearray(b[:4])
    n = 0
    while n < total:
        f = b[p]
        p += 1
        esq.append(f)
        if tipo == 'L':
            f = INV[f]
        if f == 255 and total - n >= 8:
            out += b[p:p + 8]
            p += 8
            n += 8
            continue
        for _ in range(8):
            if n >= total:
                break
            if f & 1:
                out.append(b[p])
                p += 1
                n += 1
            else:
                x, y = b[p], b[p + 1]
                p += 2
                esq.append(x)
                esq.append(y)
                if tipo == 'S':
                    k = (y & 15) + 3
                    dist = ((n + 0xFEE - (x | (y & 0xF0) << 4) - 1) & 4095) + 1
                else:
                    k = (x >> 4) + 3
                    dist = ((x & 15) << 8 | y) + 1
                ini = n - dist
                if ini >= 0 and dist >= k:
                    out += out[ini:ini + k]
                else:   # sobreposição, ou anel ainda zerado do SSZL
                    for q in range(ini, ini + k):
                        out.append(out[q] if q >= 0 else 0)
                n += k
            f >>= 1
    if n != total:
        raise ValueError('bloco comprimido inválido')
    return bytes(out), bytes(esq), p


def fecha_lz(dados, esq, tipo):
    """Inverso de abre_lz: devolve o bloco comprimido a partir do esqueleto e dos dados."""
    cab = 16 if tipo == 'S' else 4
    out = bytearray(esq[:cab])
    p, n, total = cab, 0, len(dados)
    while n < total:
        g = esq[p]
        p += 1
        out.append(g)
        f = INV[g] if tipo == 'L' else g
        if f == 255 and total - n >= 8:
            out += dados[n:n + 8]
            n += 8
            continue
        for _ in range(8):
            if n >= total:
                break
            if f & 1:
                out.append(dados[n])
                n += 1
            else:
                x, y = esq[p], esq[p + 1]
                p += 2
                out.append(x)
                out.append(y)
                n += ((y & 15) if tipo == 'S' else (x >> 4)) + 3
            f >>= 1
    return bytes(out)


# LZ10 lê as marcas do bit alto para o baixo e com o sentido trocado em relação ao SSZL
INV = bytes(int(f'{x ^ 255:08b}'[::-1], 2) for x in range(256))


def aplica_delta(origem, ops, lit):
    """ops: pares (literais, cópia[, deslocamento]); devolve o resultado."""
    out = bytearray()
    p = l = pos = 0
    while p < len(ops):
        n, p = le_num(ops, p)
        out += lit[l:l + n]
        l += n
        k, p = le_num(ops, p)
        if k:
            z, p = le_num(ops, p)
            pos += (z >> 1) ^ -(z & 1)
            out += origem[pos:pos + k]
            pos += k
    return bytes(out)


def refaz(base, item):
    """Reconstrói um arquivo. item = {'b': blocos da base, 's': segmentos}."""
    origem, esqs = [base], []
    for tipo, o, t in item['b']:
        d, e, _ = abre_lz(base[o:o + t], tipo)
        origem.append(d)
        esqs.append(e)
    origem, esqs = b''.join(origem), b''.join(esqs)
    out = []
    for tipo, ops, lit, eops, elit in item['s']:
        d = aplica_delta(origem, ops, lit)
        out.append(d if tipo == 'R' else fecha_lz(d, aplica_delta(esqs, eops, elit), tipo))
    return b''.join(out)


def grava_itens(itens):
    """Junta os itens num bloco só: índice JSON e depois os bytes."""
    corpo, idx = bytearray(), []
    for it in itens:
        segs = []
        for tipo, *pedacos in it['s']:
            segs.append([tipo] + [len(x) for x in pedacos])
            for x in pedacos:
                corpo += x
        idx.append([it['b'], segs])
    j = json.dumps(idx, separators=(',', ':')).encode()
    return struct.pack('<I', len(j)) + j + bytes(corpo)


def le_itens(b):
    n = struct.unpack_from('<I', b)[0]
    p, itens = 4 + n, []
    for blocos, segs in json.loads(b[4:4 + n]):
        ss = []
        for tipo, *tams in segs:
            s = [tipo]
            for t in tams:
                s.append(b[p:p + t])
                p += t
            ss.append(s)
        itens.append({'b': blocos, 's': ss})
    return itens


def _um(a):
    base, item, sha = a
    r = refaz(base, item)
    if hashlib.sha256(r).hexdigest() != sha:
        raise ValueError('um arquivo reconstruído não confere')
    return r


# --- instalação -------------------------------------------------------------------------------

def sha(caminho):
    h = hashlib.sha256()
    with open(caminho, 'rb') as f:
        while b := f.read(BLOCO):
            h.update(b)
    return h.hexdigest()


def acha_romfs(pasta):
    """Aceita a própria romfs ou uma pasta acima dela (cartão SD, pasta do Azahar...)."""
    p = Path(pasta)
    for c in (p, p / 'romfs', p / 'luma/titles' / TITULO / 'romfs',
              p / 'load/mods' / TITULO / 'romfs', p / 'Inazuma123-es-3.2/romfs'):
        if (c / 'archive.fa').is_file():
            return c
    raise Erro(f'Não achei o arquivo archive.fa da tradução em espanhol em "{pasta}".')


def confere_base(romfs, man, diz):
    diz('Conferindo a tradução em espanhol v3.2 (pode levar um minuto)...')
    for nome, (tam, h) in man['base'].items():
        c = romfs / nome
        if not c.is_file():
            raise Erro(f'Falta o arquivo {nome} na pasta da tradução em espanhol.')
        if c.stat().st_size != tam or sha(c) != h:
            raise Erro(f'O arquivo {nome} não é o esperado. É preciso a tradução em espanhol v3.2 de '
                       '13/12/2026, com os nomes "Occidentales" e com a atualização 1.1 (1.4.0) do jogo.')


def instala(romfs, saida, jogo=None, conversor=None, paralelos=None, dados=AQUI / 'dados', diz=print):
    """jogo: cópia japonesa (.3ds, .cia ou pasta). Sem ela os vídeos ficam como na v3.2."""
    man = json.loads((dados / 'manifesto.json').read_text('utf8'))
    pac = dados / 'diferencas.xz'
    remendo = dados / 'code.ips'
    vid = dados / 'videos.xz'
    if sha(pac) != man['pacote'] or sha(vid) != man['pacote_videos'] or sha(remendo) != man['remendo']:
        raise Erro('O pacote está incompleto ou danificado. Baixe e descompacte de novo.')
    romfs, saida = acha_romfs(romfs), Path(saida)
    final = saida / 'luma/titles' / TITULO / 'romfs'
    if final.exists():
        raise Erro(f'A pasta "{final}" já existe. Escolha outra pasta de saída.')
    if jogo:
        jogo = videos.acha_jogo(jogo)
    confere_base(romfs, man, diz)
    resultado = dict(man['resultado'])
    if not jogo:
        resultado['archive.fa'] = man['sem_videos']
    tam = resultado['archive.fa'][0]
    saida.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(saida).free < tam + (900 << 20 if jogo else 100 << 20):
        raise Erro(f'Falta espaço: são necessários {(tam + 1e9) / 1e9:.1f} GB livres em "{saida}".')
    prontos, cache = {}, saida / 'videos_em_andamento'
    if jogo:
        conv = videos.acha_conversor(conversor, saida / 'conversor', diz)
        diz('Montando os vídeos em português. É a parte demorada, de 20 minutos a mais de uma hora.\n'
            'Se parar no meio, rode de novo com a mesma pasta de saída: os vídeos prontos são aproveitados.')
        prontos = videos.faz_todos(man['videos'], vid, jogo, romfs / 'archive.fa', conv, cache, diz, paralelos)
    itens = le_itens(lzma.decompress(pac.read_bytes()))
    obra = saida / 'INCOMPLETO_romfs'
    if obra.exists():
        raise Erro(f'Sobrou uma instalação interrompida em "{obra}". Apague essa pasta e tente de novo.')
    (obra / 'cro').mkdir(parents=True)
    try:
        diz('Copiando a base...')
        for nome in man['base']:
            shutil.copyfile(romfs / nome, obra / nome)
        diz('Aplicando o português...')
        with open(romfs / 'archive.fa', 'rb') as f, open(obra / 'archive.fa', 'r+b') as g:
            def tarefas():
                for r, it in zip(man['arquivos'], itens):
                    if r[0] == 'archive.fa':
                        f.seek(r[1])
                        b = f.read(r[2])
                    else:
                        b = (romfs / r[0]).read_bytes()
                    yield b, it, r[-1]
            with ProcessPoolExecutor(min(8, os.cpu_count() or 2)) as ex:
                n = len(itens)
                for k, (r, b) in enumerate(zip(man['arquivos'], ex.map(_um, tarefas(), chunksize=16)), 1):
                    if r[0] == 'archive.fa':
                        _, _, _, pos, fe, _ = r
                        g.seek(pos)
                        g.write(b)
                        g.seek(fe)
                        g.write(struct.pack('<II', pos - man['dados_fa'], len(b)))
                    else:
                        (obra / r[0]).write_bytes(b)
                    if k % 500 == 0 or k == n:
                        diz(f'  {k} de {n}')
            for v in man['videos'] if jogo else ():
                b = prontos[v['nome']].read_bytes()
                g.seek(v['pos'])
                g.write(b)
                g.seek(v['fe'])
                g.write(struct.pack('<II', v['pos'] - man['dados_fa'], len(b)))
        diz('Conferindo o resultado...')
        for nome, (t, h) in resultado.items():
            if (obra / nome).stat().st_size != t or sha(obra / nome) != h:
                raise Erro(f'O arquivo {nome} não ficou como deveria. Nada foi instalado.')
        final.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(remendo, final.parent / 'code.ips')   # proteção contra travamento; vale no Luma e no Azahar
        obra.rename(final)
    except BaseException:
        shutil.rmtree(obra, ignore_errors=True)
        raise
    for p in (cache, saida / 'conversor'):
        shutil.rmtree(p, ignore_errors=True)
    return final


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8', errors='replace')
    a = argparse.ArgumentParser(description='Tradução de Inazuma Eleven 1-2-3!! para português.')
    a.add_argument('espanhol', nargs='?', help='pasta onde está a tradução em espanhol v3.2')
    a.add_argument('saida', nargs='?', help='pasta nova onde gravar a versão em português')
    a.add_argument('--jogo', help='cópia japonesa descriptografada do jogo (.3ds, .cia ou pasta com o archive.fa)')
    a.add_argument('--sem-videos', action='store_true', help='não monta os vídeos; as legendas ficam em espanhol')
    a.add_argument('--conversor', help='pasta do mobipeg v2.1 já baixado')
    a.add_argument('--paralelos', type=int, help='quantos vídeos montar ao mesmo tempo')
    a.add_argument('--imagens-4x', action='store_true', help='gera também as imagens em 4x, só para o Azahar')
    a.add_argument('--ampliador', help='pasta do Real-ESRGAN (ncnn-vulkan) já baixado')
    o = a.parse_args()
    try:
        e = o.espanhol or input('Pasta da tradução em espanhol v3.2 (pode arrastar para cá): ').strip().strip('"')
        j = None if o.sem_videos else o.jogo or input(
            'Arquivo japonês do jogo, .3ds ou .cia descriptografado (pode arrastar para cá): ').strip().strip('"')
        if not j and not o.sem_videos:
            raise Erro('Sem o arquivo do jogo não dá para montar os vídeos. Para instalar com os vídeos em '
                       'espanhol, use a opção --sem-videos.')
        s = o.saida or input('Pasta onde gravar a versão em português [português]: ').strip().strip('"') or 'português'
        hd = o.imagens_4x or not (o.espanhol and o.saida) and input(
            'Gerar também as imagens em 4x? Só servem para o emulador Azahar, pedem uma placa de vídeo com '
            'Vulkan e 5 GB livres. [s/N]: ').strip().lower().startswith('s')
        f = instala(e, s, j, o.conversor, o.paralelos)
    except (Erro, videos.ErroVideo, OSError, ValueError, EOFError) as x:
        print('\nNão deu certo:', x)
        return 1
    print(f'\nPronto! A tradução está em:\n  {f}\nVeja no LEIA-ME.txt para onde copiar.')
    if hd:
        try:
            print(f'\nAs imagens em 4x estão em:\n  {imagens.faz(f, s, o.ampliador)}')
        except (imagens.ErroImagem, OSError, ValueError) as x:
            print('\nA tradução está pronta, mas as imagens em 4x não deram certo:', x,
                  '\nPara tentar só elas de novo, abra "Imagens 4x para o Azahar.bat".')
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
