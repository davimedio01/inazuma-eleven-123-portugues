#!/usr/bin/env python3
"""Prepara as legendas e os letreiros dos vídeos para o pacote público.

    python release/ptbr/gera_videos.py quadros|grava|regrava|junta [filtro]

Usa os vídeos que já estão em work/. Para cada um calcula só o que muda sobre os vídeos do jogo, em
blocos de 2x2 pontos, e confere que o instalador chega aos mesmos quadros. O resultado fica em
work/shared/teste_pt/vid/pac/ (um arquivo por vídeo) e, depois de "junta", em
work/shared/levantamento/video/videos.xz e videos.json.
"""
import collections
import hashlib
import json
import lzma
import os
import struct
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, 'work/shared/levantamento')
import codifica  # noqa: E402
import grava as legenda  # noqa: E402
import videos  # noqa: E402
from base import ES, JP, Fa  # noqa: E402

V = Path(legenda.V)
OBRA = Path('work/shared/teste_pt/vid/pac')
L, A, Q = videos.L, videos.A, videos.QUADRO
CONV = codifica.ENC


def sha(b):
    return hashlib.sha256(b).hexdigest()


def le_tudo(cmd):
    r = subprocess.run([str(x) for x in cmd], stdin=subprocess.DEVNULL, capture_output=True)
    assert r.returncode == 0, r.stderr[-300:]
    return np.frombuffer(r.stdout, np.uint8)


def yuv(f, prog=CONV, *op):
    return le_tudo([prog, '-v', 'error', '-i', f, *op, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']).reshape(-1, Q)


def blocos(d):
    """Máscara (160, 120) de blocos alterados a partir de um quadro YUV de diferenças."""
    y = d[:L * A].reshape(A, L)
    y = y[::2, ::2] | y[1::2, ::2] | y[::2, 1::2] | y[1::2, 1::2]
    c = d[L * A:].reshape(2, A // 2, L // 2)
    return y | c[0] | c[1]


def remendo(base, tipos, quadro):
    """tipos: 0 = fica, 1 = copia da outra fonte, 2 = pontos novos."""
    tr, pontos = [], []
    q, qy = quadro.tobytes(), L * 2 * len(tipos)
    for y in range(len(tipos)):
        t, x = tipos[y], 0
        while x < L // 2:
            k = int(t[x])
            f = x
            while f < L // 2 and t[f] == k:
                f += 1
            if k:
                i, n = y * (L // 2) + x, f - x
                tr.append(struct.pack('<HBB', i, n, k - 1))
                if k == 2:
                    for o, m in ((2 * y * L + 2 * x, 2 * n), ((2 * y + 1) * L + 2 * x, 2 * n),
                                 (qy + i, n), (qy + qy // 4 + i, n)):
                        pontos.append(q[o:o + m])
            x = f
    return struct.pack('<BH', base, len(tr)) + b''.join(tr) + b''.join(pontos)


def guarda(caminho, rem, seq, info):
    """rem: lista de remendos; seq: número do remendo de cada quadro."""
    corrido = []
    for k in seq:
        if corrido and corrido[-1][0] == k:
            corrido[-1][1] += 1
        else:
            corrido.append([k, 1])
    n = OBRA / caminho.replace('/', '-')
    n.with_suffix('.rem').write_bytes(b''.join(rem))
    n.with_suffix('.json').write_text(json.dumps(
        dict(info, nome=caminho, tams=[len(x) for x in rem], seq=corrido)), 'utf8')


def legendado(p):
    """Vídeo japonês com a faixa de legenda."""
    j = V / 'jp' / legenda.local(p)
    a, b = yuv(j), yuv(j, 'ffmpeg', '-vf', legenda.filtro(p))
    if a.shape != b.shape:
        return p, f'ERRO quadros {a.shape} {b.shape}'
    larg = (30 if '/pv_' in p else 34) // 2
    t = np.zeros((A // 2, L // 2), np.uint8)
    t[:, :larg] = 2
    rem, achado, seq, fora = [], {}, [], 0
    for x, y in zip(a, b):
        m = blocos(x != y)
        fora += int(m[:, larg:].sum())
        r = remendo(0, t, y)
        k = achado.setdefault(sha(r), len(rem))
        if k == len(rem):
            rem.append(r)
        if videos.aplica(r, {0: x.tobytes()}) != y.tobytes():
            return p, f'ERRO: quadro {len(seq)} difere fora da faixa ({fora} blocos)'
        seq.append(k)
    guarda(p, rem, seq, {'fontes': [0]})
    return p, f'{len(seq)} quadros, {len(rem)} remendos'


# vídeos com letreiro na imagem: caminho -> fonte de base (0 japonês, 1 espanhol)
def letreiro(a):
    p, npy, base = a
    n = Path(npy).stem[3:]
    novo = np.ascontiguousarray(np.rot90(np.load(npy), -1, (1, 2)))
    alt = novo.shape[1]        # 320 na tela de baixo; 400 na de cima, que roda a 30 quadros por segundo
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{L}x{alt}', '-r', '24',
                        '-i', '-', '-pix_fmt', 'yuv420p', '-f', 'rawvideo', '-'], input=novo.tobytes(),
                       capture_output=True, check=True)
    ny = np.frombuffer(r.stdout, np.uint8).reshape(-1, L * alt * 3 // 2)
    arqs = [V / 'pl' / f'{k}_{n}.moflex' for k in ('jp', 'es')]
    rgb = [le_tudo(['ffmpeg', '-v', 'error', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']).reshape(-1, alt, L, 3)
           if f.exists() else None for f in arqs]
    dois = all(x is not None and x.shape == novo.shape for x in rgb)
    rem, seq, achado, nb, cop = [], [], {}, 0, 0
    junta = lambda d: d.reshape(alt // 2, 2, L // 2, 2).any((1, 3))  # noqa: E731
    for i in range(len(novo)):
        d = junta((novo[i] != rgb[base][i]).any(2))
        t = d.astype(np.uint8) * 2
        if dois and d.any():
            t[d & ~junta((novo[i] != rgb[1 - base][i]).any(2))] = 1
        nb += int((t == 2).sum())
        cop += int((t == 1).sum())
        r = remendo(base, t, ny[i])
        k = achado.setdefault(sha(r), len(rem))
        if k == len(rem):
            rem.append(r)
        seq.append(k)
    guarda(p, rem, seq, {'fontes': [base] + ([1 - base] if cop else [])} | ({'tela': [alt, 30]} if alt != A else {}))
    return p, f'letreiro: {len(seq)} quadros, {nb} blocos novos, {cop} copiados da outra versão'


def lista():
    jp = Fa(JP)
    nomes = {legenda.local(q): q for q in jp.index if q.endswith('.moflex')}
    logs = {json.loads(x)['p']: json.loads(x)['qp'] for x in open(V / 'pt_log.jsonl', encoding='utf8')}
    npy = {f.stem[3:].replace('inazuma', 'ie').replace('_blizzard', '_b') + '.moflex': f
           for f in (V / 'pl').glob('pt_*.npy')}
    let = [(nomes[n], str(f), 0 if 'a3m31a' in n or 'ie2-a2y' in n else 1) for n, f in npy.items()]
    iguais = [nomes[f] for f in os.listdir(V / 'pt') if nomes[f] not in logs and f not in npy]
    assert len(logs) + len(let) + len(iguais) == 137
    return nomes, logs, let, iguais


# limites medidos nos vídeos japoneses e espanhóis, que rodam bem no 3DS
MEDIA, PICO, QUADRO_MAX = 1880, 5900, 58000


def taxa(f):
    """(média em kbps, pior segundo em kbps, maior quadro em bytes) da imagem do vídeo."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'packet=size',
                        '-of', 'csv=p=0', str(f)], capture_output=True, text=True, check=True).stdout
    t = [int(x.strip(',')) for x in r.split() if x.strip(',')]
    fps = 24
    s = np.convolve(t, np.ones(min(fps, len(t))), 'valid')
    return sum(t) * 8 * fps / len(t) / 1000, s.max() * 8 / 1000, max(t)


def regrava(a):
    """Grava pelo caminho do instalador com a melhor qualidade que cabe nos limites do console."""
    p, melhor = a
    n = OBRA / p.replace('/', '-')
    f = json.loads(n.with_suffix('.json').read_text('utf8'))
    if f.get('feito') == melhor:
        return p, 'já estava pronto'
    b, rem, o = n.with_suffix('.rem').read_bytes(), [], 0
    for t in f['tams']:
        rem.append(b[o:o + t])
        o += t
    seq = [k for k, v in f['seq'] for _ in range(v)]
    fa, fontes = (Fa(JP), Fa(ES)), {}
    for k in f['fontes']:
        fontes[k] = n.with_suffix(f'.f{k}')
        fontes[k].write_bytes(fa[k].read(p))
    for qp in range(melhor, 29):
        novo = n.with_suffix('.novo')
        novo.write_bytes(videos.grava(CONV, fontes, seq, rem, qp, n.with_suffix('.sai'), None, *f.get('tela', (A, 24))))
        m, pico, q = taxa(novo)
        if m <= MEDIA and pico <= PICO and q <= QUADRO_MAX:
            break
    for x in fontes.values():
        x.unlink()
    n.with_suffix('.json').write_text(json.dumps(dict(f, qp=qp, feito=melhor)), 'utf8')
    return p, f'qp {qp}, {novo.stat().st_size} bytes, média {m:.0f}, pico {pico:.0f} kbps, maior quadro {q}'


def main(passo, filtro=''):
    OBRA.mkdir(parents=True, exist_ok=True)
    nomes, logs, let, iguais = lista()
    if filtro:                 # só estes letreiros
        let, logs = [x for x in let if filtro in x[0]], logs if passo == 'junta' else {}
    if passo == 'regrava':
        if os.name == 'nt':    # prioridade baixa, herdada pelos programas de vídeo
            import ctypes
            k = ctypes.windll.kernel32
            k.GetCurrentProcess.restype = ctypes.c_void_p
            k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x40)
        todos = [json.loads(f.read_text('utf8'))['nome'] for f in sorted(OBRA.glob('*.json'))]
        with ThreadPoolExecutor(5) as ex:
            for r in ex.map(regrava, [(p, 13) for p in todos if filtro in p]):
                print(*r, flush=True)
    elif passo == 'quadros':
        with ProcessPoolExecutor(6) as ex:
            for f, args in ((letreiro, let), (legendado, sorted(logs))):
                for p, t in ex.map(f, args):
                    if f is letreiro or 'ERRO' in t:
                        print(p, t, flush=True)
        print('prontos', len(list(OBRA.glob('*.rem'))), sum(f.stat().st_size for f in OBRA.glob('*.rem')))
    elif passo == 'grava':     # os letreiros são gravados de novo, já pelo caminho do instalador
        es, jp = Fa(ES), Fa(JP)

        def um(a):
            p = a[0]
            n = OBRA / p.replace('/', '-')
            f = json.loads(n.with_suffix('.json').read_text('utf8'))
            b, rem, o = n.with_suffix('.rem').read_bytes(), [], 0
            for t in f['tams']:
                rem.append(b[o:o + t])
                o += t
            seq = [k for k, v in f['seq'] for _ in range(v)]
            fontes = {}
            for k in f['fontes']:
                fontes[k] = n.with_suffix(f'.f{k}')
                fontes[k].write_bytes((jp, es)[k].read(p))
            alvo = V / 'pt' / legenda.local(p)
            velho, qp = alvo.stat().st_size if alvo.exists() else 0, 18 if p.startswith('inazuma1') else 20
            r = videos.grava(CONV, fontes, seq, rem, qp, n.with_suffix('.sai'), None, *f.get('tela', (A, 24)))
            n.with_suffix('.novo').write_bytes(r)
            n.with_suffix('.json').write_text(json.dumps(dict(f, qp=qp)), 'utf8')
            return p, len(r), velho, len((jp, es)[1].read(p))
        with ThreadPoolExecutor(8) as ex:
            for r in ex.map(um, let):
                print(*r, flush=True)
    else:
        corpo, idx, ficha = bytearray(), [], []
        es, jp = Fa(ES), Fa(JP)
        cont = collections.Counter()
        for p in sorted(nomes.values()):
            n = OBRA / p.replace('/', '-')
            if p in iguais:
                fim, f = jp.read(p), {'fontes': [0]}
            elif n.with_suffix('.json').exists():
                f = json.loads(n.with_suffix('.json').read_text('utf8'))
                fim = (V / 'pt' / legenda.local(p)).read_bytes()
                f.setdefault('qp', logs.get(p))
                idx.append([p, f['tams'], f['seq']])
                corpo += n.with_suffix('.rem').read_bytes()
            else:
                continue
            fontes = [sha((jp, es)[k].read(p)) if k in f['fontes'] else None for k in (0, 1)]
            v = {'nome': p, 'sha': sha(fim), 'tam': len(fim), 'fontes': fontes}
            v |= {k: f[k] for k in ('qp', 'tela') if k in f}
            cont['qp' in f] += 1
            ficha.append(v)
        j = json.dumps(idx, separators=(',', ':')).encode()
        x = lzma.compress(struct.pack('<I', len(j)) + j + bytes(corpo), preset=9 | lzma.PRESET_EXTREME)
        (V / 'videos.xz').write_bytes(x)
        (V / 'videos.json').write_text(json.dumps(ficha), 'utf8')
        print(dict(cont), 'aberto', len(corpo), 'pacote', len(x))


if __name__ == '__main__':
    main(*sys.argv[1:])
