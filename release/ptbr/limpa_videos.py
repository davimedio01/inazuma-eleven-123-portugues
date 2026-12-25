#!/usr/bin/env python3
"""Limpa os vídeos com IA (Real-ESRGAN, modelo de animação) sem mudar o tamanho deles.

    python release/ptbr/limpa_videos.py [filtro]

Parte dos quadros exatos do pacote (vídeo do jogo + remendos em português), amplia 2x, reduz de volta a
320x240, devolve a faixa de legenda sem IA e grava com a melhor qualidade que cabe nos limites do 3DS.
Resultado em work/shared/levantamento/video/pt_ia/. Pode ser interrompido: continua de onde parou.
"""
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gera_videos as G  # noqa: E402
import videos  # noqa: E402

IA = Path('work/shared/herramientas/realesrgan/bin').resolve()
FORA, TMP = G.V / 'pt_ia', G.V / 'ia_tmp'
LOG = G.V / 'pt_ia.jsonl'
VAGAS = threading.Semaphore(7)      # vídeos já limpos à espera do codificador, para não encher o disco


def alvo(p):
    """(quadros YUV em pé, altura, quadros por segundo, tem legenda) como a versão atual."""
    n = G.OBRA / p.replace('/', '-')
    f = json.loads(n.with_suffix('.json').read_text('utf8')) if n.with_suffix('.json').exists() else {
        'fontes': [0], 'tams': [3], 'seq': [[0, None]]}
    alt, fps = f.get('tela', (G.A, 24))
    fontes = {}
    for k in f['fontes']:
        a = TMP / f'{n.name}.f{k}'
        a.write_bytes(G.Fa((G.JP, G.ES)[k]).read(p))
        if f['seq'][0][1] is None:      # vídeo sem remendo: o tamanho e o ritmo vêm dele
            w, alt, r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries',
                                        'stream=width,height,r_frame_rate', '-of', 'csv=p=0', str(a)],
                                       capture_output=True, text=True, check=True).stdout.strip().strip(',').split(',')[:3]
            alt, (c, d) = int(alt), map(int, r.split('/'))
            fps = round(c / d)
            assert int(w) == G.L, (p, w)
        q = G.L * alt * 3 // 2
        fontes[k] = G.le_tudo([G.CONV, '-v', 'error', '-i', a, '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-']).reshape(-1, q)
        a.unlink()
    if f['seq'][0][1] is None:
        return fontes[0], alt, fps, False
    b, rem, o = n.with_suffix('.rem').read_bytes(), [], 0
    for t in f['tams']:
        rem.append(b[o:o + t])
        o += t
    seq = [k for k, v in f['seq'] for _ in range(v)]
    r = np.stack([np.frombuffer(bytes(videos.aplica(rem[k], {c: v[i].tobytes() for c, v in fontes.items()}, alt)), np.uint8)
                  for i, k in enumerate(seq)])
    return r, alt, fps, alt == G.A


def limpa(p):
    ori, alt, fps, faixa = alvo(p)
    d = TMP / p.replace('/', '-')
    shutil.rmtree(d, ignore_errors=True)
    (d / 'a').mkdir(parents=True)
    (d / 'b').mkdir()
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{G.L}x{alt}', '-i', '-', '-vf',
                    'transpose=2', '-compression_level', '1', str(d / 'a/%05d.png')], input=ori.tobytes(), check=True)
    subprocess.run([str(IA / 'realesrgan-ncnn-vulkan.exe'), '-i', str(d / 'a'), '-o', str(d / 'b'), '-m', str(IA / 'models'),
                    '-n', 'realesr-animevideov3', '-s', '2', '-f', 'png', '-j', '3:2:3'], capture_output=True, check=True)
    assert len(os.listdir(d / 'b')) == len(ori), p
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(d / 'b/%05d.png'), '-vf',
                        f'scale={alt}:{G.L}:flags=lanczos,transpose=1', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-'],
                       capture_output=True, check=True).stdout
    shutil.rmtree(d)
    novo = np.frombuffer(r, np.uint8).reshape(ori.shape).copy()
    ny = G.L * alt
    if faixa:       # a legenda e a tarja preta não passam pela IA
        w = 30 if '/pv_' in p else 34
        y, o = novo[:, :ny].reshape(-1, alt, G.L), ori[:, :ny].reshape(-1, alt, G.L)
        s = (o[:, :, :w] < 24).mean((1, 2)) > .6
        y[s, :, :w] = o[s, :, :w]
        c, o = novo[:, ny:].reshape(-1, 2, alt // 2, G.L // 2), ori[:, ny:].reshape(-1, 2, alt // 2, G.L // 2)
        c[s, :, :, :w // 2] = o[s, :, :, :w // 2]
    dif = float(np.abs(novo[::7, :ny].astype(np.int16) - ori[::7, :ny]).mean())
    assert dif < 8, (p, dif)
    return novo, alt, fps, dif


def codifica(p, novo, alt, fps, dif, t):
    try:
        o = TMP / (G.legenda.local(p) + '.sai')
        for qp in range(13, 31):
            r = subprocess.run([G.CONV, '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'yuv420p',
                                '-s:v', f'{G.L}x{alt}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'mobiclip', '-mobiclip', '1',
                                '-moflex', '1', '-qp', str(qp), '-pix_fmt', 'yuv420p', '-threads', '1', '-x264opts',
                                'mvrange=32', '-f', 'moflex', str(o)], input=novo.tobytes(), capture_output=True)
            assert r.returncode == 0, (p, r.stderr[-300:])
            o.write_bytes(videos.deita(o.read_bytes()))
            m, pico, q = G.taxa(o)
            if m <= G.MEDIA and pico <= G.PICO and q <= G.QUADRO_MAX:
                break
        n = subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries',
                            'stream=nb_read_packets', '-of', 'csv=p=0', str(o)], capture_output=True, text=True).stdout
        assert int(n.strip().strip(',')) == len(novo), (p, n, len(novo))
        tam = o.stat().st_size
        os.replace(o, FORA / G.legenda.local(p))
        with open(LOG, 'a', encoding='utf8') as h:
            h.write(json.dumps(dict(p=p, qp=qp, tam=tam, media=m, pico=pico, quadro=q, dif=dif)) + '\n')
        print(p, f'{len(novo)} quadros, qp {qp}, {tam} bytes, média {m:.0f}, pico {pico:.0f}, quadro {q}, dif {dif:.2f},',
              round(time.time() - t), 's', flush=True)
    finally:
        VAGAS.release()


def main(filtro=''):
    if os.name == 'nt':
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)      # abaixo do normal
    FORA.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True)
    feito = {json.loads(x)['p'] for x in open(LOG, encoding='utf8')} if LOG.exists() else set()
    todos = [p for p in sorted(G.lista()[0].values()) if filtro in p]
    falta = [p for p in todos if p not in feito or not (FORA / G.legenda.local(p)).exists()]
    print(len(todos), 'vídeos, faltam', len(falta), flush=True)
    with ThreadPoolExecutor(5) as ex:
        fs = []
        for p in falta:
            VAGAS.acquire()
            t = time.time()
            fs.append(ex.submit(codifica, p, *limpa(p), t))
        for f in fs:
            f.result()
    print('pronto', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
