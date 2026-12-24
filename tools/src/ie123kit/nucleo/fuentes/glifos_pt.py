"""Glifos do português do Brasil nas fontes BCFNT do jogo (FONT12, FONT12T e FONT8).

Autorizado pelo usuário em 2026-12-24. Só ACRESCENTA letras: não muda caixa, tamanho,
espaçamento nem quebra de linha. ``tools/font_patch.py`` (congelado v20) não é tocado; os
seus 15 portadores continuam valendo aqui, com os mesmos códigos.

O motor converte Shift-JIS em Unicode e procura o glifo pelo codepoint Unicode. Por isso
cada letra ausente ocupa um caractere grego (o "portador"), repintado na fonte. Os 16
novos usam U+03B1..U+03C4 (SJIS 83BF..83D1), que existem nas três fontes. Ficam livres
U+03A0 (È no IE3 em espanhol) e U+03B6, U+03BB e U+03BD (grupos de letras da v3.2).

Cada glifo é a letra original da fonte mais o acento, com o CWDH da letra base. Só í e Í
ganham os pixels que o acento ocupa além do i.
"""
from __future__ import annotations

import struct
from pathlib import Path

from ie123kit.nucleo.fuentes.bcfnt import BCFNT

__all__ = ["PLAN_ES", "PLAN_NOVOS", "PLAN_PT", "FontePT", "aplicar", "compor"]

# (letra, base, acento, codepoint do portador)
PLAN_ES = (
    ("á", "a", "agudo", 0x0391), ("é", "e", "agudo", 0x0392), ("í", "i", "agudo", 0x0393),
    ("ó", "o", "agudo", 0x0394), ("ú", "u", "agudo", 0x0395), ("ü", "u", "trema", 0x0396),
    ("ñ", "n", "til", 0x0397), ("Á", "A", "agudo", 0x0398), ("É", "E", "agudo", 0x0399),
    ("Í", "I", "agudo", 0x039A), ("Ó", "O", "agudo", 0x039B), ("Ú", "U", "agudo", 0x039C),
    ("Ñ", "N", "til", 0x039D), ("¡", "!", "giro", 0x039E), ("¿", "?", "giro", 0x039F),
)
PLAN_NOVOS = (
    ("ã", "a", "til", 0x03B1), ("õ", "o", "til", 0x03B2), ("â", "a", "circunflexo", 0x03B3),
    ("ê", "e", "circunflexo", 0x03B4), ("ô", "o", "circunflexo", 0x03B5),
    ("à", "a", "grave", 0x03C1), ("ç", "c", "cedilha", 0x03B7),
    ("Ã", "A", "til", 0x03B8), ("Õ", "O", "til", 0x03B9), ("Â", "A", "circunflexo", 0x03BA),
    ("Ê", "E", "circunflexo", 0x03C3), ("Ô", "O", "circunflexo", 0x03BC),
    ("À", "A", "grave", 0x03C4), ("Ç", "C", "cedilha", 0x03BE),
    ("ª", "a", "ordinal", 0x03BF), ("º", "o", "ordinal", 0x03C0),
)
PLAN_PT = PLAN_ES + PLAN_NOVOS

# Desenhos em intensidade 0-f; "alto" quando sobram 4 linhas sobre a letra, "baixo" com menos.
_ALTO = {
    "agudo": ("..5f9", ".2ec.", ".9c1."),
    "grave": ("9f5..", ".ce2.", ".1c9."),
    "circunflexo": ("..df4..", ".9b9e1.", "3e2.9b."),
    "til": ("4ee6.6b", "b63ced5"),
    "trema": ("bb..bb", "bb..bb"),
}
_BAIXO = {
    "agudo": (".4f9", ".cb."),
    "grave": ("9f4.", ".bc."),
    "circunflexo": (".7fc..", "5d2ca."),
    "til": ("5fd6d", "c2bf6"),
    "trema": ("bb..bb",),
}
_AGUDO_I = (".9e", "2e4")               # estreito, para í/Í
_CEDILHA_CHEIA = (".fff.", "fff..")     # letra com contorno de FONT12T
_CEDILHA = {3: (".9c..", ".2ce.", ".bfa."), 2: (".8d2.", ".cf6.")}


def _morton(x: int, y: int) -> int:
    return sum((((x >> i) & 1) << (2 * i)) | (((y >> i) & 1) << (2 * i + 1)) for i in range(3))


class FontePT:
    """Leitor/escritor de células A4 (4 bpp) e LA4 (8 bpp), com a margem real de 1 px."""

    def __init__(self, dados: bytes):
        self.data = bytearray(dados)
        self.b = BCFNT(self.data)
        self.t = self.b.tglp()
        self.bpp = self.t["sheet_size"] * 8 // (self.t["sheet_w"] * self.t["sheet_h"])
        if (self.t["fmt"], self.bpp) not in ((11, 4), (9, 8)):
            raise ValueError(f"formato de folha sem suporte: {self.t['fmt']} / {self.bpp} bpp")
        self.cmap: dict[int, int] = {}
        for c in self.b.cmaps():
            self.cmap.update(c["entries"])

    def _pos(self, gi: int, x: int, y: int) -> tuple[int, int]:
        t = self.t
        folha, celula = divmod(gi, t["ncols"] * t["nrows"])
        lin, col = divmod(celula, t["ncols"])
        px, py = col * (t["cell_w"] + 1) + 1 + x, lin * (t["cell_h"] + 1) + 1 + y
        n = ((py // 8) * (t["sheet_w"] // 8) + px // 8) * 64 + _morton(px % 8, py % 8)
        inicio = t["sheet_data"] + folha * t["sheet_size"]
        return (inicio + n, 0) if self.bpp == 8 else (inicio + n // 2, 4 * (n % 2))

    def ler(self, gi: int) -> list[list[int]]:
        mascara = 0xFF if self.bpp == 8 else 0xF
        saida = []
        for y in range(self.t["cell_h"]):
            linha = []
            for x in range(self.t["cell_w"]):
                o, s = self._pos(gi, x, y)
                linha.append((self.data[o] >> s) & mascara)
            saida.append(linha)
        return saida

    def escrever(self, gi: int, grade: list[list[int]]) -> None:
        mascara = 0xFF if self.bpp == 8 else 0xF
        for y, linha in enumerate(grade):
            for x, v in enumerate(linha):
                o, s = self._pos(gi, x, y)
                self.data[o] = (self.data[o] & ~(mascara << s) & 0xFF) | (v << s)

    def cwdh(self, gi: int) -> int:
        o = self.b.cwdh_off
        while o:
            ini, fim, prox = struct.unpack_from("<HHI", self.data, o)
            if ini <= gi <= fim:
                return o + 8 + (gi - ini) * 3
            o = prox
        raise ValueError(f"glifo {gi} sem CWDH")


def _caixa(g, corte):
    ys = [y for y, l in enumerate(g) if any(v >= corte for v in l)]
    xs = [x for l in g for x, v in enumerate(l) if v >= corte]
    if not ys:
        raise ValueError("letra base vazia")
    return min(xs), ys[0], max(xs), ys[-1]


def _encolher(g, y0, y1, n):
    """Tira n linhas do miolo da letra (as mais parecidas com a vizinha); a base não se move."""
    linhas = [l[:] for l in g[y0:y1 + 1]]
    for _ in range(n):
        i = min(range(2, len(linhas) - 2),
                key=lambda k: (sum(abs(a - b) for a, b in zip(linhas[k], linhas[k - 1])),
                               abs(k - len(linhas) // 2)))
        del linhas[i]
    vazia = [0] * len(g[0])
    return [vazia[:] for _ in range(y0 + n)] + linhas + [l[:] for l in g[y1 + 1:]]


def _carimbar(g, desenho, cx2, topo):
    larg = len(desenho[0])
    x0 = max(0, min(len(g[0]) - larg, (cx2 - larg + 1) // 2))
    for dy, linha in enumerate(desenho):
        for dx, ch in enumerate(linha):
            v = 0 if ch == "." else int(ch, 16)
            if v and 0 <= topo + dy < len(g):
                g[topo + dy][x0 + dx] = max(g[topo + dy][x0 + dx], v)


def compor(tinta: list[list[int]], acento: str, base: str = "a",
           contorno: bool = False) -> list[list[int]]:
    """Compõe letra + acento em intensidades 0-15, sem cortar nem sair da célula."""
    g = [l[:] for l in tinta]
    x0, y0, x1, y1 = _caixa(g, 6)
    if acento == "giro":
        x0, y0, x1, y1 = _caixa(g, 1)
        s = [[0] * len(g[0]) for _ in g]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                s[y1 - y + y0][x1 - x + x0] = g[y][x]
        return s
    if acento == "cedilha":
        livre = min(3, len(g) - 1 - y1)
        if livre < 2:
            g = [l[:] for l in _encolher(g, y0, y1, 2 - livre)]
            n = 2 - livre
            g = g[n:] + [[0] * len(g[0]) for _ in range(n)]
            y1 -= n
            livre = 2
        for y in range(y1 + 1, len(g)):
            g[y] = [0] * len(g[0])
        _carimbar(g, _CEDILHA_CHEIA if contorno else _CEDILHA[livre], x0 + x1, y1 + 1)
        return g
    if base == "i":                       # tira o pingo antes de acentuar
        meio = (y0 + y1) // 2             # o vão é a linha mais vazia acima do meio
        y = min(range(y0 + 1, meio + 1), key=lambda k: sum(g[k]))
        for k in range(y + 1):
            g[k] = [0] * len(g[0])
        x0, y0, x1, y1 = _caixa(g, 6)
    desenho = _ALTO[acento] if y0 >= 4 else _BAIXO[acento]
    if base in "iI" and acento == "agudo" and not contorno:
        desenho = _AGUDO_I
    falta = len(desenho) + (1 if len(g) >= 16 else 0) - y0
    if falta > 0:
        g = _encolher(g, y0, y1, falta)
        y0 += falta
    for y in range(y0):                   # só halo de antialias acima da letra
        g[y] = [0] * len(g[0])
    folga = 1 if y0 > len(desenho) else 0
    _carimbar(g, desenho, x0 + x1, y0 - folga - len(desenho))
    return g


def _ordinal(pequena, larg, alt, topo):
    """ª/º: letra pequena no alto e um traço embaixo."""
    x0, y0, x1, y1 = _caixa(pequena, 6)
    g = [[0] * larg for _ in range(alt)]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[topo + y - y0][x - x0] = pequena[y][x]
    fim = topo + y1 - y0 + 2
    for x in range(x1 - x0 + 1):
        g[fim][x] = 12
    return g


def _contornar(g):
    """LA4 da letra larga de FONT12T: branco com contorno preto opaco de 1 px."""
    alt, larg = len(g), len(g[0])
    s = [[0] * larg for _ in range(alt)]
    for y in range(alt):
        for x in range(larg):
            if g[y][x]:
                s[y][x] = (g[y][x] << 4) | 0xF
            elif any(g[j][i] for j in range(max(0, y - 1), min(alt, y + 2))
                     for i in range(max(0, x - 1), min(larg, x + 2))):
                s[y][x] = 0x0F
    return s


def _tinta(f: FontePT, gi: int, contorno: bool) -> list[list[int]]:
    """Intensidades 0-15. Em LA4, 0F é contorno na letra larga, mas tinta cheia na estreita."""
    bruto = f.ler(gi)
    if f.bpp == 4:
        return bruto
    return [[(v >> 4) or (15 if v and not contorno else 0) for v in linha] for linha in bruto]


def aplicar(dados: bytes, *, largura_cheia: bool = False, pequena: bytes | None = None,
            plano=PLAN_PT) -> bytes:
    """Devolve a fonte com as letras do plano; o tamanho e os demais glifos não mudam.

    ``largura_cheia`` parte das letras largas (U+FF01..), como o diálogo do IE1. ``pequena``
    é a FONT8, de onde sai o desenho de ª e º; sem ela, usa-se a própria fonte.
    """
    f = FontePT(dados)
    menor = FontePT(pequena) if pequena is not None else f
    for letra, base, acento, cp in plano:
        origem = ord(base) + (0xFEE0 if largura_cheia else 0)
        if origem not in f.cmap or cp not in f.cmap:
            raise ValueError(f"{letra!r}: falta U+{origem:04X} ou U+{cp:04X} na fonte")
        contorno = f.bpp == 8 and largura_cheia
        tinta = _tinta(f, f.cmap[origem], contorno)
        if acento == "ordinal":
            topo = 1 if contorno else (2 if f.t["cell_h"] >= 16 else 0)
            cp_menor = origem if menor is f else ord(base)
            fonte_menor = _tinta(menor, menor.cmap[cp_menor], menor is f and contorno)
            if menor is f:                # FONT8: tira uma linha para caber com o traço
                _, y0, _, y1 = _caixa(fonte_menor, 6)
                fonte_menor = _encolher(fonte_menor, y0, y1, 1)
            nova = _ordinal(fonte_menor, f.t["cell_w"], f.t["cell_h"], topo)
            if contorno:
                nova = [[0] + l[:-1] for l in nova]
        else:
            nova = compor(tinta, acento, base, contorno)
        if contorno:
            nova = _contornar(nova)
        elif f.bpp == 8:
            nova = [[(v << 4) | 0xF if v else 0 for v in l] for l in nova]
        gi = f.cmap[cp]
        f.escrever(gi, nova)
        de, para = f.cwdh(f.cmap[origem]), f.cwdh(gi)
        esq, larg, avanco = struct.unpack_from("<bBB", f.data, de)
        # Em í/Í o acento passa da largura do i: sem isto o motor o cortaria.
        sobra = max(0, _caixa(nova, 1)[2] + 1 - larg) if base in "iI" else 0
        struct.pack_into("<bBB", f.data, para, esq, larg + sobra, avanco + sobra)
    return bytes(f.data)


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(description="Acrescenta as letras do português às fontes BCFNT.")
    p.add_argument("entrada", type=Path, help="pasta com FONT12, FONT12T e FONT8 .bcfnt originais")
    p.add_argument("saida", type=Path, help="pasta de saída (dentro de work/)")
    p.add_argument("--largura-cheia", action="store_true")
    a = p.parse_args(argv)
    if a.entrada.resolve() == a.saida.resolve():
        p.error("a saída não pode ser a pasta dos originais")
    a.saida.mkdir(parents=True, exist_ok=True)
    pequena = (a.entrada / "FONT8.bcfnt").read_bytes()
    for nome in ("FONT12", "FONT12T", "FONT8"):
        dados = (a.entrada / f"{nome}.bcfnt").read_bytes()
        nova = aplicar(dados, largura_cheia=a.largura_cheia,
                       pequena=None if nome == "FONT8" else pequena)
        (a.saida / f"{nome}.bcfnt").write_bytes(nova)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
