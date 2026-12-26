#!/usr/bin/env python3
"""Gera o pacote público da tradução: só as diferenças em relação à tradução em espanhol v3.2.

    python release/ptbr/gera_pacote.py ROMFS_ES ROMFS_PT ROMFS_JP VIDEOS SAIDA

Os blocos comprimidos (SSZL e LZ10) são abertos antes de comparar, para que o pacote leve apenas os
bytes que mudaram e nunca dados do jogo recomprimidos. Nenhum .moflex (vídeo) entra: VIDEOS é a pasta
com videos.xz e videos.json (legendas e letreiros, feitos por gera_videos.py) e pt/ (vídeos prontos,
usados só para calcular o resultado esperado).
"""
import bisect
import collections
import hashlib
import json
import lzma
import mmap
import os
import shutil
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/src'))
import instalar  # noqa: E402

FORA = ('.moflex', '.sad')
CRO = ('ina_main1', 'ina_main2', 'ina_main3ogre', 'ina_menu')


def num(v):
    o = bytearray()
    while v > 127:
        o.append(v & 127 | 128)
        v >>= 7
    o.append(v)
    return bytes(o)


def igual(s, a, t, b):
    """Quantos bytes coincidem a partir de s[a] e t[b]."""
    lim, n, q = min(len(s) - a, len(t) - b), 0, 64
    while n < lim:
        q = min(q, lim - n)
        if s[a + n:a + n + q] == t[b + n:b + n + q]:
            n += q
            q *= 4
        elif q == 1:
            break
        else:
            q = max(1, q // 4)
    return n


def delta(s, t, dica=0, minimo=6):
    passo = 1 if len(s) < 1 << 18 else 8
    mapa = None
    ops, lit, corr = bytearray(), bytearray(), bytearray()
    i, pos = 0, 0
    while i < len(t):
        a = i + dica
        k = igual(s, a, t, i) if 0 <= a < len(s) else 0
        if k < minimo and i + k < len(t):
            if mapa is None:
                mapa = {}
                for x in range(0, len(s) - 7, passo):
                    mapa.setdefault(s[x:x + 8], x)
            x = mapa.get(t[i:i + 8])
            if x is not None and (m := igual(s, x, t, i)) >= max(8, k):
                a, k = x, m
        if k >= minimo or k and i + k == len(t):
            z = a - pos
            ops += num(len(corr)) + num(k) + num(z * 2 if z >= 0 else -z * 2 - 1)
            lit += corr
            corr.clear()
            pos, dica = a + k, a - i
            i += k
        else:
            corr.append(t[i])
            i += 1
    if corr:
        ops += num(len(corr)) + num(0)
        lit += corr
    r = bytes(ops), bytes(lit)
    assert instalar.aplica_delta(s, *r) == t
    return r


def eh_lz(b, tipo):
    try:
        d, e, n = instalar.abre_lz(b, tipo)
        return (d, e, n) if instalar.fecha_lz(d, e, tipo) == b[:n] else None
    except (IndexError, ValueError, struct.error):
        return None


def faz(a):
    """(nome, base, novo, índices) -> item do pacote."""
    nome, b, n, ib, im = a
    if b[:4] == b'SSZL' and n[:4] == b'SSZL':
        ib, im = {0: (0, len(b))}, {0: (0, len(n))}
        tipo = 'S'
    else:
        tipo = 'L'
    blocos, orig, esq, segs, cru = [], [b], [], [], 0
    tam, et = len(b), 0
    for i, (o, t) in sorted(im.items(), key=lambda x: x[1]):
        if i not in ib or o < cru:
            continue
        bo, bt = ib[i]
        x, y = b[bo:bo + bt], n[o:o + t]
        if o > cru:   # enchimento entre blocos
            segs.append(['R', *delta(b'', n[cru:o]), b'', b''])
        cru = o + t
        dx = dy = None
        if x != y and (tipo == 'S' or x[:1] == y[:1] == b'\x10'):
            dx, dy = eh_lz(x, tipo), eh_lz(y, tipo)
        if not dx or not dy:
            segs.append(['R', *delta_par(b, y, bo, bt), b'', b''])
            continue
        segs.append([tipo, *delta_par(dx[0], dy[0], 0, None, tam), *delta_par(dx[1], dy[1], 0, None, et)])
        blocos.append([tipo, bo, bt])
        orig.append(dx[0])
        esq.append(dx[1])
        tam += len(dx[0])
        et += len(dx[1])
        if dy[2] < t:
            segs.append(['R', *delta(b'', y[dy[2]:]), b'', b''])
    if cru < len(n):
        segs.append(['R', *delta_par(b, n[cru:], min(cru, len(b)), len(b)), b'', b''])
    it = {'b': blocos, 's': segs}
    assert instalar.refaz(b, it) == n, nome
    return nome, it


def delta_par(s, t, ini, tam=None, soma=None):
    """delta de t contra s[ini:ini+tam]; soma é a posição desse trecho na origem do instalador."""
    ops, lit = delta(s[ini:ini + tam] if tam is not None else s, t)
    v0 = ini if soma is None else soma
    if v0 and ops:   # corrige o deslocamento da primeira cópia
        _, p = instalar.le_num(ops, 0)
        k, q = instalar.le_num(ops, p)
        if k:
            z, r = instalar.le_num(ops, q)
            v = ((z >> 1) ^ -(z & 1)) + v0
            ops = ops[:q] + num(v * 2 if v >= 0 else -v * 2 - 1) + ops[r:]
    return ops, lit


def abre_fa(p):
    """{caminho: (posição, tamanho, posição da ficha de posição e tamanho)} de um archive.fa, e o início dos dados."""
    with open(p, 'rb') as f:
        d = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    de, _, fe, nomes, dados = struct.unpack_from('<5i', d, 4)

    def nome(x):
        o = nomes + x
        return d[o:d.find(b'\0', o)].decode('shift-jis', 'replace')
    r = {}
    for i in range(struct.unpack_from('<H', d, 24)[0]):
        o = de + i * 24
        n = struct.unpack_from('<H', d, o + 4)[0]
        nb, ff = struct.unpack_from('<II', d, o + 8)
        pasta = nome(struct.unpack_from('<I', d, o + 20)[0])
        for q in range(n):
            f = fe + (ff + q) * 16
            _, x, pos, tam = struct.unpack_from('<IIII', d, f)
            r[pasta + nome(nb + x)] = dados + pos, tam, f + 8
    return d, r, dados


def indice(h):
    """Índice de um .pkh PackNum do tipo 0: {id: (posição, tamanho)}."""
    if h[:7] != b'PackNum' or struct.unpack_from('<H', h, 0x12)[0]:
        return {}
    r = {}
    for o in range(0x30, len(h) - 11, 12):
        i, p, t = struct.unpack_from('<III', h, o)
        if i != 0xFFFFFFFF:
            r[i] = p, t
    return r


def main(es, pt, jp, vid, saida):
    es, pt, jp, vid, saida = map(Path, (es, pt, jp, vid, saida))
    a, ia, dados = abre_fa(es / 'archive.fa')
    n, im, _ = abre_fa(pt / 'archive.fa')
    assert set(ia) == set(im)
    pos_usadas = collections.Counter(v[0] for v in ia.values())
    ordem = sorted(pos_usadas)
    le = lambda d, x: d[x[0]:x[0] + x[1]]  # noqa: E731
    mudou, fora, cont = [], [], collections.Counter()
    for p in ia:
        if le(a, ia[p]) != le(n, im[p]):
            (fora if p.lower().endswith(FORA) else mudou).append(p)
    tarefas = []
    for p in mudou:
        h = p[:-1] + 'h'
        k = [indice(le(d, i[h])) if p.endswith('.pkb') and h in i else {} for d, i in ((a, ia), (n, im))]
        tarefas.append((p, le(a, ia[p]), le(n, im[p]), *k))
    for c in CRO:
        x, y = ((q / f'cro/{c}.cro').read_bytes() for q in (es, pt))
        if x != y:
            tarefas.append((f'cro/{c}.cro', x, y, {}, {}))
    print('alterados', len(mudou), 'vídeos fora', len(fora))
    with ProcessPoolExecutor() as ex:
        itens = dict(ex.map(faz, tarefas, chunksize=8))
    fim, arquivos, lista = len(a), [], []
    novos = {t[0]: t[2] for t in tarefas}
    for p, v in novos.items():
        it = itens[p]
        lista.append(it)
        h = hashlib.sha256(v).hexdigest()
        cont[os.path.splitext(p)[1]] += sum(len(s[2]) for s in it['s'])
        if p.startswith('cro/'):
            arquivos.append([p, h])
            continue
        o, t, fe = ia[p]
        k = bisect.bisect_right(ordem, o)
        lim = (ordem[k] if k < len(ordem) else len(a)) - o
        if len(v) > lim or pos_usadas[o] > 1:
            o2 = fim + -fim % 16
            fim = o2 + len(v)
        else:
            o2 = o
        arquivos.append(['archive.fa', o, t, o2, fe, h])
    print('bytes novos por tipo', dict(cont.most_common()))
    shutil.rmtree(saida, ignore_errors=True)
    (saida / 'dados').mkdir(parents=True)
    cru = instalar.grava_itens(lista)
    x = lzma.compress(cru, preset=9 | lzma.PRESET_EXTREME)
    (saida / 'dados/diferencas.xz').write_bytes(x)
    nomes = ['archive.fa'] + [f'cro/{c}.cro' for c in CRO]
    # resultado esperado do archive.fa, calculado sem gravar em disco
    m = bytearray(a[:])
    m += bytes(fim - len(m))
    for r, v in zip(arquivos, novos.values()):
        if r[0] == 'archive.fa':
            m[r[3]:r[3] + len(v)] = v
            struct.pack_into('<II', m, r[4], r[3] - dados, len(v))
    sem = [len(m), hashlib.sha256(m).hexdigest()]
    # vídeos: vão por último, para que a instalação sem eles seja o começo desta
    _, ij, _ = abre_fa(jp / 'archive.fa')
    prontos = json.loads((vid / 'videos.json').read_text('utf8'))
    lidos = {hashlib.sha256(b).hexdigest(): b for b in (f.read_bytes() for f in (vid / 'pt').glob('*.moflex'))}
    for v in prontos:
        p, b = v['nome'], lidos[v['sha']]
        o, _, fe = ia[p]
        k = bisect.bisect_right(ordem, o)
        if len(b) > (ordem[k] if k < len(ordem) else len(a)) - o or pos_usadas[o] > 1:
            m += bytes(-len(m) % 16)
            o = len(m)
            m += b
        else:
            m[o:o + len(b)] = b
        struct.pack_into('<II', m, fe, o - dados, len(b))
        v['pos'], v['fe'] = o, fe
        v['fontes'] = [h and [*i[p][:2], h] for i, h in zip((ij, ia), v['fontes'])]
    vx = (vid / 'videos.xz').read_bytes()
    (saida / 'dados/videos.xz').write_bytes(vx)
    ips = Path(__file__).with_name('code.ips').read_bytes()
    (saida / 'dados/code.ips').write_bytes(ips)
    ficha = lambda b: [len(b), hashlib.sha256(b).hexdigest()]  # noqa: E731
    man = {'versao': '0.3.1', 'base': {q: ficha((es / q).read_bytes()) for q in nomes},
           'resultado': {'archive.fa': ficha(m)} | {q: ficha((pt / q).read_bytes()) for q in nomes[1:]},
           'pacote': hashlib.sha256(x).hexdigest(), 'sem_videos': sem,
           'pacote_videos': hashlib.sha256(vx).hexdigest(),
           'remendo': hashlib.sha256(ips).hexdigest(), 'videos': prontos, 'dados_fa': dados, 'arquivos': arquivos}
    (saida / 'dados/manifesto.json').write_text(json.dumps(man, separators=(',', ':')), 'utf8')
    for f in ('instalar.py', 'videos.py', 'imagens.py', 'LEIA-ME.txt', 'Instalar.bat',
              'Imagens 4x para o Azahar.bat'):
        if (q := Path(__file__).with_name(f)).exists():
            shutil.copyfile(q, saida / f)
    print('pacote', len(x), 'bytes; aberto', len(cru))


if __name__ == '__main__':
    main(*sys.argv[1:])
