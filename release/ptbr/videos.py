"""Vídeos em português, montados no computador de quem instala.

O pacote não leva nenhum vídeo do jogo: leva as legendas e os letreiros traduzidos, como blocos de
pontos por quadro. Aqui eles são desenhados sobre os vídeos da cópia do próprio usuário e o vídeo é
gravado de novo com o mobipeg. Só usa a biblioteca padrão do Python.
"""
import hashlib
import json
import lzma
import os
import shutil
import struct
import subprocess
import sys
import threading
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

L, A = 240, 320                # quadro guardado em pé (a tela de cima tem 400 de altura: veja 'tela')
QUADRO = L * A * 3 // 2
MOBIPEG = ('https://github.com/quatric/mobipeg/releases/download/v2.1/mobipeg-windows-x86.zip',
           '168e0cb04e83641a51fd5bf4734e31fd2d0cda1f3945111dd9de725fe1aca17a')
SEM_JANELA = {'creationflags': 0x08000000} if os.name == 'nt' else {}


class ErroVideo(Exception):
    """Problema que o usuário pode resolver."""


# --- cópia japonesa do jogo -------------------------------------------------------------------

def _alinha(v, n):
    return v + -v % n


def _acha_no_romfs(f, ncch, nome):
    """(posição, tamanho) de um arquivo da raiz do RomFS de uma partição NCCH."""
    f.seek(ncch)
    c = f.read(0x200)
    if c[0x100:0x104] != b'NCCH':
        raise ErroVideo('O arquivo do jogo está criptografado ou não é o jogo. É preciso a cópia '
                        'descriptografada, a mesma que o instalador em espanhol aceita.')
    base = ncch + struct.unpack_from('<I', c, 0x1B0)[0] * 0x200
    f.seek(base)
    v = f.read(0x60)
    if v[:4] != b'IVFC':
        raise ErroVideo('O arquivo do jogo está criptografado. É preciso a cópia descriptografada, a '
                        'mesma que o instalador em espanhol aceita.')
    n3 = base + _alinha(0x60 + struct.unpack_from('<I', v, 8)[0], 1 << struct.unpack_from('<I', v, 0x4C)[0])
    f.seek(n3)
    h = struct.unpack('<10I', f.read(40))
    f.seek(n3 + h[3])
    pastas = f.read(h[4])
    f.seek(n3 + h[7])
    fichas = f.read(h[8])
    o = struct.unpack_from('<I', pastas, 12)[0]      # primeiro arquivo da raiz
    while o != 0xFFFFFFFF:
        _, prox, pos, tam, _, n = struct.unpack_from('<IIQQII', fichas, o)
        if fichas[o + 32:o + 32 + n].decode('utf-16-le') == nome:
            return n3 + h[9] + pos, tam
        o = prox
    raise ErroVideo('Este arquivo não é o jogo japonês: falta o archive.fa. Não use o da atualização.')


def acha_jogo(caminho):
    """(arquivo, posição do archive.fa dentro dele). Aceita .3ds, .cia, .cxi, archive.fa ou uma pasta."""
    p = Path(caminho)
    if p.is_dir():
        for c in (p / 'archive.fa', p / 'romfs/archive.fa'):
            if c.is_file():
                return c, 0
        raise ErroVideo(f'Não achei o archive.fa em "{p}".')
    if not p.is_file():
        raise ErroVideo(f'Não achei o arquivo do jogo: "{p}".')
    with open(p, 'rb') as f:
        c = f.read(0x200)
        if c[:4] == b'B123':
            return p, 0
        if c[0x100:0x104] == b'NCSD':
            ncch = struct.unpack_from('<I', c, 0x120)[0] * 0x200
        elif c[0x100:0x104] == b'NCCH':
            ncch = 0
        elif c[:4] == b'\x20\x20\0\0':
            cab, _, _, cert, tik, tmd = struct.unpack_from('<IHHIII', c)
            ncch = sum(_alinha(x, 64) for x in (cab, cert, tik, tmd))
        else:
            raise ErroVideo('O arquivo informado não é um .3ds nem um .cia do jogo.')
        return p, _acha_no_romfs(f, ncch, 'archive.fa')[0]


# --- conversor --------------------------------------------------------------------------------

def acha_conversor(caminho, pasta, diz):
    """Programa ffmpeg do mobipeg: o informado pelo usuário ou o baixado e conferido."""
    nome = 'ffmpeg.exe' if os.name == 'nt' else 'ffmpeg'
    if caminho:
        p = Path(caminho)
        p = p / nome if p.is_dir() else p
        if not p.is_file():
            raise ErroVideo(f'Não achei o {nome} do mobipeg em "{caminho}".')
        return p
    if os.name != 'nt':
        raise ErroVideo('Fora do Windows, baixe o mobipeg v2.1 em https://github.com/quatric/mobipeg/releases '
                        'e informe a pasta dele com --conversor.')
    pasta = Path(pasta)
    if (pasta / 'ok').is_file():
        return pasta / nome
    url, esperado = MOBIPEG
    zip_ = pasta / 'mobipeg.zip'
    pasta.mkdir(parents=True, exist_ok=True)
    diz('Baixando o conversor de vídeo mobipeg (24 MB)...')
    try:
        with urllib.request.urlopen(url, timeout=60) as r, open(zip_, 'wb') as g:
            shutil.copyfileobj(r, g)
    except OSError as e:
        raise ErroVideo(f'Não consegui baixar o conversor ({e}). Baixe {url}, descompacte e informe a '
                        'pasta com --conversor.') from e
    if hashlib.sha256(zip_.read_bytes()).hexdigest() != esperado:
        zip_.unlink()
        raise ErroVideo('O conversor baixado não é o esperado e não foi usado. Veja no LEIA-ME.txt como '
                        'informar outro com --conversor.')
    with zipfile.ZipFile(zip_) as z:
        for i in z.infolist():
            if not i.is_dir():
                (pasta / Path(i.filename).name).write_bytes(z.read(i))
    zip_.unlink()
    (pasta / 'ok').write_text('')
    return pasta / nome


# --- desenho e gravação -----------------------------------------------------------------------

def aplica(remendo, fontes, alt=A):
    """Desenha um remendo. Formato: base, nº de trechos, trechos (bloco, tamanho, tipo) e pontos.

    Cada bloco tem 2x2 pontos. Tipo 0 copia da outra fonte; tipo 1 traz os pontos no próprio remendo.
    """
    b, n = struct.unpack_from('<BH', remendo)
    f = bytearray(fontes[b])
    p, qy = 3 + 4 * n, L * alt
    for i in range(n):
        ini, tam, tipo = struct.unpack_from('<HBB', remendo, 3 + 4 * i)
        y, x = divmod(ini, L // 2)
        for o, t in ((2 * y * L + 2 * x, 2 * tam), ((2 * y + 1) * L + 2 * x, 2 * tam),
                     (qy + ini, tam), (qy + qy // 4 + ini, tam)):
            if tipo:
                f[o:o + t] = remendo[p:p + t]
                p += t
            else:
                f[o:o + t] = fontes[1 - b][o:o + t]
    return f


def le_pacote(b):
    """{nome: (quadros, lista de remendos)}; quadros traz o número do remendo de cada quadro."""
    n = struct.unpack_from('<I', b)[0]
    p, r = 4 + n, {}
    for nome, tams, seq in json.loads(b[4:p]):
        rem = []
        for t in tams:
            rem.append(b[p:p + t])
            p += t
        r[nome] = [k for k, v in seq for _ in range(v)], rem
    return r


def deita(b):
    """Marca o vídeo como gravado de lado, como os originais (byte de layout 0x16)."""
    d, n, p = bytearray(b), 0, b.find(b'L2')
    while p >= 0:
        if d[p + 14:p + 16] == b'\x03\x0d':
            d[p + 28] = 0x10 | d[p + 28] & 15
            n += 1
        p = b.find(b'L2', p + 2)
    if not n:
        raise ValueError('vídeo sem marca de layout')
    return bytes(d)


def grava(conv, fontes, quadros, remendos, qp, destino, parar=None, alt=A, fps=24):
    """Lê os vídeos de fontes ({0: japonês, 1: espanhol}), desenha e grava em destino."""
    abre = {k: subprocess.Popen([str(conv), '-v', 'error', '-i', str(f), '-f', 'rawvideo', '-pix_fmt', 'yuv420p',
                                 '-'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, **SEM_JANELA) for k, f in fontes.items()}
    tmp, quadro = Path(f'{destino}.tmp'), L * alt * 3 // 2
    sai = subprocess.Popen([str(conv), '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt',
                            'yuv420p', '-s:v', f'{L}x{alt}', '-r', str(fps), '-i', '-', '-an', '-c:v', 'mobiclip',
                            '-mobiclip', '1', '-moflex', '1', '-qp', str(qp), '-pix_fmt', 'yuv420p', '-threads',
                            '1', '-x264opts', 'mvrange=32', '-f', 'moflex', str(tmp)], stdin=subprocess.PIPE,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **SEM_JANELA)
    try:
        for q in quadros:
            if parar is not None and parar.is_set():
                raise InterruptedError('interrompido')
            v = {k: p.stdout.read(quadro) for k, p in abre.items()}
            if any(len(x) != quadro for x in v.values()):
                raise ValueError('vídeo mais curto que o esperado')
            sai.stdin.write(aplica(remendos[q], v, alt))
        sai.stdin.close()
        if sai.wait():
            raise ValueError('o conversor falhou')
    finally:
        for p in (*abre.values(), sai):
            if p.poll() is None:
                p.kill()
                p.wait()
        for p in abre.values():
            p.stdout.close()
    b = deita(tmp.read_bytes())
    tmp.unlink()
    return b


def faz_todos(man, pacote, jogo, es_fa, conv, cache, diz, paralelos=None):
    """Monta os vídeos em cache/ e devolve {nome: arquivo}. Um vídeo já pronto não é refeito."""
    leg = le_pacote(lzma.decompress(Path(pacote).read_bytes()))
    arq, inicio = jogo
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    trava, parar = threading.Lock(), threading.Event()

    def le(caminho, pos, tam):
        with open(caminho, 'rb') as f:
            f.seek(pos)
            return f.read(tam)

    diz('Conferindo os vídeos do jogo...')
    for v in man:
        for k, (c, o) in enumerate(((arq, inicio), (es_fa, 0))):
            if (f := v['fontes'][k]) and hashlib.sha256(le(c, o + f[0], f[1])).hexdigest() != f[2]:
                raise ErroVideo('O arquivo do jogo não é a versão esperada (japonesa 1.0, sem tradução).'
                                if k == 0 else 'Um vídeo da tradução em espanhol não é o esperado.')

    def um(v):
        nome, final = v['nome'], cache / (v['nome'].replace('/', '-') + '.pronto')
        if final.is_file() and hashlib.sha256(final.read_bytes()).hexdigest() == v['sha']:
            return nome, final
        if parar.is_set():
            return nome, None
        fontes = {}
        try:
            for k, (c, o) in enumerate(((arq, inicio), (es_fa, 0))):
                if (f := v['fontes'][k]) is None:
                    continue
                fontes[k] = cache / f'{final.name}.{k}'
                fontes[k].write_bytes(le(c, o + f[0], f[1]))
            if 'qp' in v:
                b = grava(conv, fontes, *leg[nome], v['qp'], final, parar, *v.get('tela', (A, 24)))
            else:
                b = fontes[0].read_bytes()     # igual ao japonês
            if hashlib.sha256(b).hexdigest() != v['sha']:
                raise ErroVideo(f'O vídeo {nome} não ficou como deveria. O conversor precisa ser o mobipeg v2.1.')
            with trava:
                final.with_suffix('.novo').write_bytes(b)
                final.with_suffix('.novo').replace(final)
        except BaseException:
            parar.set()
            raise
        finally:
            for f in fontes.values():
                f.unlink(missing_ok=True)
        return nome, final

    # os vídeos maiores primeiro, para o tempo restante não enganar no fim
    lista = sorted(man, key=lambda v: -v['tam'])
    r, n = {}, len(lista)
    with ThreadPoolExecutor(paralelos or max(1, (os.cpu_count() or 2) - 1)) as ex:
        try:
            for k, t in enumerate(as_completed([ex.submit(um, v) for v in lista]), 1):
                nome, f = t.result()
                r[nome] = f
                diz(f'  vídeo {k} de {n}')
        except BaseException:
            parar.set()
            raise
    return r


if __name__ == '__main__':
    sys.exit('Use o instalar.py.')
