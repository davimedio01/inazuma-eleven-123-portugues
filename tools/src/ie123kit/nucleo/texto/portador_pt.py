"""Codificação do português: cada letra ausente do Shift-JIS vira o seu portador grego.

Equivale a ``sjis_portador.es_encode`` e ``dialogue_typography.encode_fullwidth``, com o
plano de ``glifos_pt`` (as fontes precisam ter sido geradas por ``glifos_pt.aplicar``).
Diferença deliberada: um caractere sem suporte é erro, nunca "?".
"""
from __future__ import annotations

import re

from ie123kit.nucleo.fuentes.glifos_pt import PLAN_PT

__all__ = ["PORTADORES", "pt_encode", "pt_encode_largo"]

PORTADORES = {letra: chr(cp) for letra, _b, _a, cp in PLAN_PT}
_TABELA = str.maketrans({**PORTADORES, "“": '"', "”": '"', "‘": "'", "’": "'",
                         "—": "-", "–": "-", "…": "..."})
_CONTROLE = re.compile(r"(\\[nf]|%[0-9]*[A-Za-z])")


def pt_encode(texto: str, limite: int | None = None) -> bytes:
    """Letra estreita. Com ``limite`` (bytes), recusa o texto que não cabe em vez de cortar."""
    saida = texto.translate(_TABELA).encode("shift_jis")
    if limite is not None and len(saida) > limite:
        raise ValueError(f"texto com {len(saida)} bytes, limite {limite}: {texto!r}")
    return saida


def pt_encode_largo(texto: str) -> bytes:
    """Letra larga (diálogo do IE1); preserva os códigos de controle ``\\n``, ``\\f`` e ``%2F``."""
    saida = []
    for parte in _CONTROLE.split(texto):
        if _CONTROLE.fullmatch(parte):
            saida.append(parte)
            continue
        for ch in parte.translate(_TABELA):
            saida.append("\u3000" if ch == " " else chr(ord(ch) + 0xFEE0) if "!" <= ch <= "~" else ch)
    return "".join(saida).encode("shift_jis")
