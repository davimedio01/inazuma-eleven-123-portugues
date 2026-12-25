"""Letras do português: plano, codificação e escrita em BCFNT sintética (sem dados do jogo)."""
from __future__ import annotations

import struct

import pytest

from ie123kit.nucleo.config.congelados import cargar
from ie123kit.nucleo.config.raiz import find_root
from ie123kit.nucleo.fuentes.glifos_pt import PLAN_ES, PLAN_NOVOS, PLAN_PT, FontePT, aplicar
from ie123kit.nucleo.texto.portador_pt import PORTADORES, pt_encode, pt_encode_largo
from ie123kit.nucleo.texto.sjis_portador import es_encode

LETRAS = "áàâãéêíóôõúüçñÁÀÂÃÉÊÍÓÔÕÚÇÑªº¡¿"


def _fonte(bpp: int, larga: bool = False) -> bytes:
    """CFNT mínima: 16x16 células de 15x16, um bloco por letra base."""
    desloc = 0xFEE0 if larga else 0
    cps = sorted({ord(b) + desloc for _l, b, _a, _c in PLAN_PT} | {ord("a"), ord("o")}
                 | {c for _l, _b, _a, c in PLAN_PT})
    folha = 256 * 272 * bpp // 8
    dados = 0x80
    cwdh = dados + folha
    n = len(cps)
    tam_cwdh = 16 + 3 * n + (-3 * n % 4)
    cmap = cwdh + tam_cwdh
    corpo = struct.pack("<H", n) + b"".join(struct.pack("<HH", c, i) for i, c in enumerate(cps))
    out = bytearray(cmap + 20 + len(corpo))
    struct.pack_into("<4sHHIII", out, 0, b"CFNT", 0xFEFF, 0x14, 0x3000000, len(out), 4)
    struct.pack_into("<4sIBBHBBBBIIIBBBB", out, 0x14, b"FINF", 32, 1, 16, 0, 0, 8, 8, 1,
                     0x40, cwdh + 8, cmap + 8, 16, 15, 13, 0)
    struct.pack_into("<4sIBBBBIHHHHHHI", out, 0x38, b"TGLP", 0, 15, 16, 13, 15, folha, 1,
                     11 if bpp == 4 else 9, 16, 16, 256, 272, dados)
    struct.pack_into("<4sIHHI", out, cwdh, b"CWDH", tam_cwdh, 0, n - 1, 0)
    for i in range(n):
        struct.pack_into("<bBB", out, cwdh + 16 + 3 * i, 0, 8, 9)
    struct.pack_into("<4sIHHHHI", out, cmap, b"CMAP", 20 + len(corpo), 0, 0xFFFF, 2, 0, 0)
    out[cmap + 20:] = corpo
    f = FontePT(bytes(out))
    cheio = 0xF if bpp == 4 else 0xFF
    for c in cps:
        if 0x391 <= c <= 0x3C0:
            continue
        ch = chr(c - desloc if c >= 0xFF00 else c)
        topo = 2 if ch.isupper() or ch in "!?" else 5
        g = [[cheio if topo <= y <= 12 and x < (2 if ch in "iI" else 7) else 0
              for x in range(15)] for y in range(16)]
        if ch == "i":
            g[2][0] = g[2][1] = cheio
        f.escrever(f.cmap[c], g)
    return bytes(f.data)


def test_plano_cobre_o_portugues_e_nao_colide():
    assert {l for l, *_ in PLAN_PT} == set(LETRAS)
    cps = [p[3] for p in PLAN_PT]
    assert len(set(cps)) == len(cps) == 31
    assert 0x03A0 not in cps                      # È do IE3 em espanhol


def test_portadores_antigos_iguais_aos_congelados():
    plan = cargar("font_patch").PLAN
    assert [(a, b, d) for a, b, _c, d in plan] == [(a, b, d) for a, b, _c, d in PLAN_ES]
    for letra, *_ in PLAN_ES:
        assert pt_encode(letra) == es_encode(letra, 8)


def test_codigos_novos():
    # Tabela de docs/TIPOGRAFIA.md: à, Ê e À fogem da sequência para conviver com a v3.2.
    codigos = [0xBF, 0xC0, 0xC1, 0xC2, 0xC3, 0xCF, 0xC5, 0xC6, 0xC7, 0xC8, 0xD0, 0xCA, 0xD1, 0xCC, 0xCD, 0xCE]
    assert pt_encode("".join(p[0] for p in PLAN_NOVOS)) == bytes(
        b for c in codigos for b in (0x83, c))
    assert pt_encode("Não!") == b"N\x83\xbfo!"
    assert pt_encode_largo("é %2Fvocê\\n") == "Β".encode("shift_jis") + b"\x81\x40%2F" \
        + "ｖｏｃδ".encode("shift_jis") + b"\\n"


def test_codificacao_reversivel():
    volta = {v: k for k, v in PORTADORES.items()}
    assert "".join(volta[c] for c in pt_encode(LETRAS).decode("shift_jis")) == LETRAS


def test_codificacao_recusa_em_vez_de_perder():
    with pytest.raises(UnicodeEncodeError):
        pt_encode("ø")
    with pytest.raises(ValueError):
        pt_encode("ação", 5)
    assert len(pt_encode("ação", 6)) == 6


def _so_portadores_mudam(antes: bytes, depois: bytes) -> list[str]:
    """Devolve os 31 desenhos; ao desfazê-los, a fonte tem de voltar byte a byte à original."""
    a, d = FontePT(antes), FontePT(depois)
    desenhos = []
    for _letra, _base, _acento, cp in PLAN_PT:
        gi = a.cmap[cp]
        desenhos.append(repr(d.ler(gi)))
        d.escrever(gi, a.ler(gi))
        o = a.cwdh(gi)
        d.data[o:o + 3] = a.data[o:o + 3]
    assert d.data == a.data
    return desenhos


@pytest.mark.parametrize("bpp,larga", [(4, False), (4, True), (8, False), (8, True)])
def test_so_muda_os_portadores(bpp, larga):
    antes = _fonte(bpp, larga)
    desenhos = _so_portadores_mudam(antes, aplicar(antes, largura_cheia=larga))
    vazio = repr([[0] * 15 for _ in range(16)])
    assert len(desenhos) == 31 and vazio not in desenhos


def test_metricas_da_base_exceto_i():
    f = FontePT(aplicar(_fonte(4)))
    for letra, base, _a, cp in PLAN_PT:
        larg = f.data[f.cwdh(f.cmap[cp]) + 1]
        assert larg == 8, letra


@pytest.mark.requiere_rom
@pytest.mark.parametrize("nome", ["FONT12", "FONT12T", "FONT8"])
@pytest.mark.parametrize("larga", [False, True])
def test_fontes_reais(nome, larga):
    pasta = find_root() / "work" / "shared" / "fuentes_jp" / "font"
    if not pasta.is_dir():
        pytest.skip("extraia as fontes em work/shared/fuentes_jp/font")
    antes = (pasta / f"{nome}.bcfnt").read_bytes()
    pequena = None if nome == "FONT8" else (pasta / "FONT8.bcfnt").read_bytes()
    depois = aplicar(antes, largura_cheia=larga, pequena=pequena)
    assert len(set(_so_portadores_mudam(antes, depois))) == 31
