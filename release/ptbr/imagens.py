#!/usr/bin/env python3
"""Imagens em 4x para o emulador Azahar, geradas no computador de quem instala. É opcional.

O pacote leva só a lista de onde estão as imagens. Elas são lidas da tradução já instalada, ampliadas
com o Real-ESRGAN (gratuito, usa a placa de vídeo) e gravadas no formato de texturas do Azahar. O 3DS
não usa este resultado. As bibliotecas numpy e opencv são baixadas para uma pasta temporária.
"""
import argparse
import hashlib
import json
import lzma
import os
import shutil
import struct
import subprocess
import sys
import urllib.request
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

TITULO = '00040000000BB800'
AQUI = Path(__file__).resolve().parent
SAIDA = Path('imagens-4x-azahar/load/textures') / TITULO
AMPLIADOR = ('https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/'
             'realesrgan-ncnn-vulkan-20220424-windows.zip',
             'abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d')
MODELO = 'realesrgan-x4plus-anime'
BIBLIOTECAS = ('numpy>=1.26,<3', 'opencv-python-headless>=4.9,<6')
SEM_JANELA = {'creationflags': 0x08000000} if os.name == 'nt' else {}
np = cv2 = None


class ErroImagem(Exception):
    """Problema que o usuário pode resolver."""


# --- programas de apoio -----------------------------------------------------------------------

def liga(pasta):
    """Carrega numpy e opencv da pasta temporária (também em cada processo auxiliar)."""
    global np, cv2
    if str(pasta) not in sys.path:
        sys.path.insert(0, str(pasta))
    import cv2 as c
    import numpy as n
    np, cv2 = n, c
    cv2.setNumThreads(1)


def acha_bibliotecas(pasta, diz):
    if not (pasta / 'ok').is_file():
        diz('Baixando as bibliotecas de imagem numpy e opencv (uns 60 MB)...')
        shutil.rmtree(pasta, ignore_errors=True)
        r = subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check',
                            '--only-binary', ':all:', '--target', str(pasta), *BIBLIOTECAS],
                           capture_output=True, text=True, errors='replace', check=False, **SEM_JANELA)
        if r.returncode:
            raise ErroImagem('Não consegui baixar as bibliotecas de imagem: ' + r.stderr.strip()[-300:])
        (pasta / 'ok').write_text('')
    liga(pasta)


def acha_ampliador(caminho, pasta, diz):
    """Programa do Real-ESRGAN: o informado pelo usuário ou o baixado e conferido."""
    nome = 'realesrgan-ncnn-vulkan' + ('.exe' if os.name == 'nt' else '')
    if caminho:
        p = Path(caminho).resolve() / nome
        if not p.is_file() or not (p.parent / 'models' / f'{MODELO}.bin').is_file():
            raise ErroImagem(f'Não achei o {nome} e a pasta models em "{caminho}".')
        return p
    if os.name != 'nt':
        raise ErroImagem('Fora do Windows, baixe o Real-ESRGAN (ncnn-vulkan) em '
                         'https://github.com/xinntao/Real-ESRGAN/releases e informe a pasta com --ampliador.')
    if not (pasta / 'ok').is_file():
        url, esperado = AMPLIADOR
        diz('Baixando o ampliador de imagens Real-ESRGAN (43 MB)...')
        pasta.mkdir(parents=True, exist_ok=True)
        z = pasta / 'ampliador.zip'
        try:
            with urllib.request.urlopen(url, timeout=60) as r, open(z, 'wb') as g:
                shutil.copyfileobj(r, g)
        except OSError as e:
            raise ErroImagem(f'Não consegui baixar o ampliador ({e}). Baixe {url}, descompacte e informe a '
                             'pasta com --ampliador.') from e
        if hashlib.sha256(z.read_bytes()).hexdigest() != esperado:
            z.unlink()
            raise ErroImagem('O ampliador baixado não é o esperado e não foi usado.')
        (pasta / 'models').mkdir(exist_ok=True)
        with zipfile.ZipFile(z) as a:
            for i in a.infolist():
                n = Path(i.filename).name
                if n.endswith(('.exe', '.dll')):
                    (pasta / n).write_bytes(a.read(i))
                elif n.startswith(MODELO + '.'):
                    (pasta / 'models' / n).write_bytes(a.read(i))
        z.unlink()
        (pasta / 'ok').write_text('')
    return pasta / nome


# --- leitura das texturas do jogo -------------------------------------------------------------

def _etc1(q):
    """q: blocos de 8 bytes (n, 8). Devolve os pontos (n, 4, 4, 3), em [linha, coluna]."""
    v = q.astype(np.uint64)
    v = sum(v[:, i] << np.uint64(8 * i) for i in range(8))

    def bits(o, n):
        return ((v >> np.uint64(o)) & np.uint64((1 << n) - 1)).astype(np.int32)

    dif, vira = bits(33, 1), bits(32, 1)
    cor = np.zeros((len(v), 2, 3), np.int32)
    for c, o in enumerate((56, 48, 40)):
        a4, b4, a5, d3 = bits(o + 4, 4), bits(o, 4), bits(o + 3, 5), bits(o, 3)
        b5 = (a5 + np.where(d3 > 3, d3 - 8, d3)) & 31
        cor[:, 0, c] = np.where(dif, a5 << 3 | a5 >> 2, a4 * 17)
        cor[:, 1, c] = np.where(dif, b5 << 3 | b5 >> 2, b4 * 17)
    tab = np.array([[2, 8], [5, 17], [9, 29], [13, 42], [18, 60], [24, 80], [33, 106], [47, 183]], np.int32)
    qual = np.stack([bits(37, 3), bits(34, 3)], 1)
    out, n = np.zeros((len(v), 4, 4, 3), np.uint8), np.arange(len(v))
    for x in range(4):
        for y in range(4):
            i = x * 4 + y
            s = np.where(vira, y // 2, x // 2)
            m = tab[qual[n, s], bits(i, 1)]
            m = np.where(bits(16 + i, 1), -m, m)
            out[:, y, x] = np.clip(cor[n, s] + m[:, None], 0, 255)
    return out


def abre_textura(d, o):
    """Lê a textura CTPK que começa em d[o]. Devolve BGRA."""
    do, = struct.unpack_from('<I', d, o + 8)
    _, tam, rel, f, w, h = struct.unpack_from('<IIIIHH', d, o + 32)
    b = np.frombuffer(d, np.uint8, tam, o + do + rel)
    y, x = np.mgrid[:h, :w]
    if f in (12, 13):
        # blocos de 4x4, quatro por ladrilho de 8x8
        q = b[:w * h // (2 if f == 12 else 1)].reshape(-1, 8)
        cor = _etc1(q if f == 12 else q[1::2])
        i = (y // 8 * (w // 8) + x // 8) * 4 + y % 8 // 4 * 2 + x % 8 // 4
        rgb = cor[i, y % 4, x % 4].astype(np.int32)
        a = np.full((h, w), 255)
        if f == 13:
            p = (x % 4) * 4 + y % 4
            a = (q[0::2][i, p // 2] >> (p % 2 * 4) & 15) * 17
        r, g, bl = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    else:
        i = (y // 8 * (w // 8) + x // 8) * 64
        for k in range(3):
            i = i + ((x >> k & 1) << 2 * k) + ((y >> k & 1) << 2 * k + 1)
        b = b.astype(np.int32)
        a = np.full((h, w), 255)
        if f == 0:
            a, bl, g, r = (b[4 * i + k] for k in range(4))
        elif f == 1:
            bl, g, r = (b[3 * i + k] for k in range(3))
        elif f == 5:
            a, r = b[2 * i], b[2 * i + 1]
            g = bl = r
        elif f == 9:
            r = g = bl = (b[i] >> 4) * 17
            a = (b[i] & 15) * 17
        elif f == 11:
            a = (b[i // 2] >> (4 * (i % 2)) & 15) * 17
            r = g = bl = np.full((h, w), 255)
        else:
            v = b[2 * i] | b[2 * i + 1] << 8
            if f == 2:
                r, g, bl = ((v >> k & 31) * 255 // 31 for k in (11, 6, 1))
                a = (v & 1) * 255
            elif f == 3:
                r, g, bl = (v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31
            elif f == 4:
                r, g, bl, a = ((v >> k & 15) * 17 for k in (12, 8, 4, 0))
            else:
                raise ValueError(f'formato de textura {f} desconhecido')
    return np.dstack([bl, g, r, a]).astype(np.uint8)


# --- ampliação --------------------------------------------------------------------------------

def _le(p):
    # imread não abre pastas com acento no Windows
    return cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_UNCHANGED)


def _grava(p, im, nivel):
    b = cv2.imencode('.png', im, [cv2.IMWRITE_PNG_COMPRESSION, nivel])[1]
    t = Path(f'{p}.parcial')
    t.write_bytes(b.tobytes())
    t.replace(p)


def espalha(q):
    """Põe a cor vizinha por baixo do transparente, para a ampliação não criar contorno."""
    v = q[..., 3] > 8
    if v.all() or not v.any():
        return q
    _, lb = cv2.distanceTransformWithLabels((~v).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    t = np.zeros((lb.max() + 1, 3), np.uint8)
    t[lb[v]] = q[v][:, :3]
    q = q.copy()
    q[..., :3] = t[lb]
    return q


def nitida(orig, m):
    """Nas letras miúdas a IA troca umas pelas outras: volta à ampliação simples com nitidez."""
    v = orig[..., 3] > 8
    g = espalha(orig)[..., :3].astype(np.float32)
    h, w = v.shape
    f, p = m[..., :3].astype(np.float32), np.ones((h, w), np.float32)
    if h > 16:
        e = np.abs(cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA) - g).max(2) * v
        e = cv2.GaussianBlur(np.maximum(e - 14, 0), (0, 0), 1.6)
        p = np.clip(e / 9, 0, 1).astype(np.float32)
        p[e < 1.5] = 0
        if p.max() < .25:
            return m
    k, z = np.ones((3, 3), np.uint8), (w * 4, h * 4)
    li = cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    li = li + 1.3 * (li - cv2.GaussianBlur(li, (0, 0), 2.6))
    li = np.clip(li, cv2.resize(cv2.erode(g, k), z, interpolation=cv2.INTER_NEAREST),
                 cv2.resize(cv2.dilate(g, k), z, interpolation=cv2.INTER_NEAREST))
    p = cv2.resize(p, z, interpolation=cv2.INTER_LINEAR)[..., None]
    r = m.copy()
    r[..., :3] = (f * (1 - p) + li * p).round()
    return r


def _tira(a):
    """Separa as texturas de um arquivo do jogo em cor (para a IA) e original (com a transparência)."""
    from instalar import abre_lz
    fa, pos, tam, itens, obra = a
    with open(fa, 'rb') as f:
        f.seek(pos)
        d = f.read(tam)
    if d[:4] == b'SSZL':
        d = abre_lz(d, 'S')[0]
    for nome, o, _ in itens:
        q = abre_textura(d, o)
        _grava(obra / 'orig' / nome, q, 1)
        _grava(obra / 'cor' / nome, np.pad(espalha(q)[..., :3], ((8, 8), (8, 8), (0, 0)), 'edge'), 1)


def _junta(a):
    nome, letras, obra, destino = a
    orig, g, m = _le(obra / 'orig' / nome), _le(obra / 'cor' / nome), _le(obra / 'ia' / nome)[..., :3]
    h, w = m.shape[:2]
    # a IA desloca um pouco as cores: a parte suave da imagem volta a ser a do original
    d = g.astype(np.float32) - cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
    d = cv2.resize(cv2.GaussianBlur(d, (0, 0), 2.5), (w, h), interpolation=cv2.INTER_LINEAR)
    m = np.clip(m + d, 0, 255).round().astype(np.uint8)[32:h - 32, 32:w - 32]
    alfa = orig[..., 3]
    if alfa.min() < 255:
        q = cv2.resize(np.pad(alfa, 8, 'edge'), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)[32:-32, 32:-32]
        if set(np.unique(alfa)) <= {0, 255}:
            q = np.clip((q.astype(np.float32) - 128) * 1.6 + 128, 0, 255)
        m = np.dstack([m, q.astype(np.uint8)])
    _grava(destino / nome, nitida(orig, m) if letras else m, 4)


def confere(romfs, man, diz):
    from instalar import sha
    fa = romfs / 'archive.fa'
    diz('Conferindo a tradução em português...')
    if [fa.stat().st_size, sha(fa)] not in (man['resultado']['archive.fa'], man['sem_videos']):
        raise ErroImagem('Esta pasta não tem a versão em português feita por este instalador.')


def faz(romfs, saida, ampliador=None, dados=AQUI / 'dados', diz=print, paralelos=None):
    """romfs: tradução instalada e já conferida. Grava em saida/imagens-4x-azahar; retoma de onde parou."""
    man = json.loads((dados / 'manifesto.json').read_text('utf8'))
    cru = (dados / 'imagens.xz').read_bytes() if (dados / 'imagens.xz').is_file() else b''
    if hashlib.sha256(cru).hexdigest() != man.get('pacote_imagens'):
        raise ErroImagem('O pacote está incompleto ou danificado. Baixe e descompacte de novo.')
    lista = json.loads(lzma.decompress(cru))
    saida = Path(saida).resolve()
    destino, apoio = saida / SAIDA, saida / 'imagens_em_andamento'
    destino.mkdir(parents=True, exist_ok=True)
    tem = set(os.listdir(destino))
    falta = [(p, t, i) for p, t, itens in lista if (i := [x for x in itens if x[0] not in tem])]
    total = sum(len(x[2]) for x in lista)
    if shutil.disk_usage(saida).free < 5 << 30:
        raise ErroImagem(f'Falta espaço: as imagens em 4x precisam de 5 GB livres em "{saida}".')
    acha_bibliotecas(apoio / 'bibliotecas', diz)
    exe = acha_ampliador(ampliador, apoio / 'ampliador', diz)
    lotes, ac = [], 0
    for p, t, itens in falta:
        if not lotes or ac > 8e6:
            lotes.append([])
            ac = 0
        lotes[-1].append((p, t, itens))
        for n, _, _ in itens:
            w, h = n.split('_')[1].split('x')
            ac += int(w) * int(h)
    feitas, obra = total - sum(len(x[2]) for x in falta), apoio / 'lote'
    diz(f'Ampliando {total - feitas} imagens. Leva uns 25 minutos numa placa de vídeo intermediária.\n'
        'Se parar no meio, rode de novo com a mesma pasta: as imagens prontas são aproveitadas.')
    n = paralelos or max(1, min(6, (os.cpu_count() or 2) - 1))
    with ProcessPoolExecutor(n, initializer=liga, initargs=(apoio / 'bibliotecas',)) as ex:
        for lote in lotes:
            shutil.rmtree(obra, ignore_errors=True)
            for s in ('orig', 'cor', 'ia'):
                (obra / s).mkdir(parents=True)
            list(ex.map(_tira, [(romfs / 'archive.fa', *x, obra) for x in lote], chunksize=4))
            nomes = [(i[0], i[2]) for x in lote for i in x[2]]
            r = subprocess.run([str(exe), '-i', str(obra / 'cor'), '-o', str(obra / 'ia'), '-m',
                                str(exe.parent / 'models'), '-n', MODELO, '-s', '4', '-f', 'png', '-j', '2:2:4'],
                               capture_output=True, text=True, errors='replace', check=False, **SEM_JANELA)
            if r.returncode or len(os.listdir(obra / 'ia')) != len(nomes):
                raise ErroImagem('O ampliador falhou. Ele precisa de uma placa de vídeo com Vulkan e o driver '
                                 'atualizado. ' + r.stderr.strip()[-200:])
            list(ex.map(_junta, [(a, b, obra, destino) for a, b in nomes], chunksize=4))
            feitas += len(nomes)
            diz(f'  {feitas} de {total} imagens')
    (destino / 'pack.json').write_text(json.dumps({
        'author': 'davimedio01', 'version': man['versao'], 'description': 'Inazuma Eleven 1-2-3 PT-BR: imagens 4x',
        'options': {'skip_mipmap': True, 'flip_png_files': True, 'use_new_hash': True}, 'textures': {}}), 'utf8')
    shutil.rmtree(apoio, ignore_errors=True)
    return saida / 'imagens-4x-azahar'


def main():
    import instalar
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8', errors='replace')
    a = argparse.ArgumentParser(description='Imagens em 4x para o Azahar, a partir da tradução já instalada.')
    a.add_argument('pasta', nargs='?', help='pasta onde o instalar.py gravou a versão em português')
    a.add_argument('--ampliador', help='pasta do Real-ESRGAN (ncnn-vulkan) já baixado')
    o = a.parse_args()
    try:
        p = Path(o.pasta or input('Pasta da versão em português já instalada (pode arrastar para cá): '
                                  ).strip().strip('"'))
        man = json.loads((AQUI / 'dados/manifesto.json').read_text('utf8'))
        romfs = instalar.acha_romfs(p)
        confere(romfs, man, print)
        f = faz(romfs, p, o.ampliador)
    except (instalar.Erro, ErroImagem, OSError, ValueError, EOFError) as x:
        print('\nNão deu certo:', x)
        return 1
    print(f'\nPronto! As imagens estão em:\n  {f}\nVeja no LEIA-ME.txt como usar no Azahar.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
