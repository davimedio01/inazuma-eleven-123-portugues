"""Gera dados/imagens.xz: a lista de onde estão as texturas que o imagens.py amplia. Não leva imagem nenhuma.

python gera_imagens.py <hd_lista.pkl> <pasta do pacote 4x pronto> <archive.fa instalado pelo pacote> <pasta do pacote>
O archive.fa tem de ser o que o instalar.py gera: a ordem interna dele é diferente da montagem local.
Rodar com o PYTHONPATH do levantamento (veja docs/GUIA_DEPLOY.md).
"""
import hashlib
import json
import lzma
import pickle
import re
import sys
from pathlib import Path

from gera_pacote import abre_fa


def main(lista, pronto, fa, pacote):
    tem = {f.name for f in Path(pronto).glob('tex1_*.png')}
    _, ind, _ = abre_fa(fa)
    por = {}
    for (h, f, w, a), (p, _, o, _) in pickle.loads(Path(lista).read_bytes()).items():
        n = f'tex1_{w}x{a}_{h:016X}_{f}.png'
        if n in tem:
            letras = a <= 16 or bool(re.search(r'/a_(menu|game|event)/|^menu/[^/]*$', p)) and f in (0, 2, 3, 4)
            por.setdefault(p, []).append([n, o, int(letras)])
    r = sorted([*ind[p][:2], sorted(v, key=lambda x: x[1])] for p, v in por.items())
    x = lzma.compress(json.dumps(r, separators=(',', ':')).encode(), preset=9 | lzma.PRESET_EXTREME)
    d = Path(pacote) / 'dados'
    (d / 'imagens.xz').write_bytes(x)
    man = json.loads((d / 'manifesto.json').read_text('utf8'))
    assert [Path(fa).stat().st_size, hashlib.sha256(Path(fa).read_bytes()).hexdigest()] == man['resultado']['archive.fa']
    man['pacote_imagens'] = hashlib.sha256(x).hexdigest()
    (d / 'manifesto.json').write_text(json.dumps(man, separators=(',', ':')), 'utf8')
    print(sum(len(v[2]) for v in r), 'imagens em', len(r), 'arquivos;', len(x), 'bytes; sem lugar', len(tem) - sum(len(v[2]) for v in r))


if __name__ == '__main__':
    main(*sys.argv[1:])
