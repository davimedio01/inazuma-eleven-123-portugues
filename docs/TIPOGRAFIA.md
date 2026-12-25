# Tipografia

A caixa e as fontes dos diálogos seguem a v20, aprovada e bloqueada. As regras do bloqueio estão em
[`AGENTS.md`](../AGENTS.md). Este documento explica como as fontes funcionam e onde ficam as letras do português.

## Fontes do jogo

- O jogo desenha com `font/FONT12.bcfnt`, `FONT12T.bcfnt` e `FONT8.bcfnt`, comuns aos três jogos. Há também
  fontes `.NFTR` herdadas do DS em `data_iz/font/`, usadas por alguns menus e pelas contas de largura.
- FONT12 e FONT8 têm formato 11, de quatro bits por ponto. **FONT12T tem formato 9, de um byte por ponto**: um
  editor de quatro bits a estraga.
- O avanço das letras comuns varia (a=9, i=4, m=13). As de largura cheia avançavam 14 na fonte japonesa; a versão
  aprovada copia para elas as medidas das letras comuns.
- O motor quebra a linha contando 12 pontos por letra, seja qual for o desenho. As consequências estão em
  [`LICOES.md`](LICOES.md).
- `tools/nftr_metrics.py` lê mapas e avanços das NFTR sem modificar nada. Os códigos são Shift-JIS.

## Como as letras com acento funcionam

O Shift-JIS não tem letras acentuadas. Cada uma ocupa o código de uma letra grega, e o desenho dessa letra é
trocado na fonte. O motor converte os bytes Shift-JIS para Unicode antes de procurar o desenho, então **é preciso
trocar o desenho do código Unicode**, não o do código Shift-JIS.

- `ie123kit.nucleo.fuentes.glifos_pt` desenha 31 letras em FONT12, FONT12T e FONT8.
- `ie123kit.nucleo.texto.portador_pt` converte o texto para os códigos dessas letras.

Autorizado pelo usuário em 2026-12-24. O bloqueio v20 continua valendo para caixa, tamanho, espaçamento, quebra de
linha e para os cinco arquivos congelados: nada disso mudou.

### Códigos

Os 15 códigos do espanhol (U+0391 a U+039F) não mudam. Os 16 novos:

| Letra | ã | õ | â | ê | ô | à | ç | Ã | Õ | Â | Ê | Ô | À | Ç | ª | º |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| U+ | 03B1 | 03B2 | 03B3 | 03B4 | 03B5 | 03C1 | 03B7 | 03B8 | 03B9 | 03BA | 03C3 | 03BC | 03C4 | 03BE | 03BF | 03C0 |
| SJIS | 83BF | 83C0 | 83C1 | 83C2 | 83C3 | 83CF | 83C5 | 83C6 | 83C7 | 83C8 | 83D0 | 83CA | 83D1 | 83CC | 83CD | 83CE |

Nenhuma letra grega apareceu na varredura dos textos japoneses dos três jogos (`eve*.pkb`, `.STR`, `.dat`,
`.txt`), das CRO e do `code.bin`. A varredura é heurística e não cobre textos em imagens.

### Uso

```
python -m ie123kit.nucleo.fuentes.glifos_pt work/shared/fuentes_jp/font work/shared/fuentes_pt/estreita
python -m ie123kit.nucleo.fuentes.glifos_pt work/shared/fuentes_jp/font work/shared/fuentes_pt/larga --largura-cheia
```

A entrada são as fontes japonesas originais. Só os 31 desenhos mudam. í e Í ficam alguns pontos mais largos que o
i, para o acento não ser cortado.

### Limites

- Visto em emulador nos três jogos. Falta ver no 3DS real.
- **Convivência com a v3.2.** Ela usa U+03B6 ("l. 1"), U+03BB ("ño"), U+03BD ("pr") e U+03C6 ("us") para grupos de
  letras em FONT12; por isso à, Ê e À ficaram em U+03C1, U+03C3 e U+03C4. A versão espanhola com nomes originais
  ainda usa U+03B1 para "Ū" e outros macrons em U+03A1 e U+03A3 a U+03A9.
- O ASCII estreito de FONT12T já vem com pontos escuros no meio do traço na fonte japonesa.

## Grupos de letras numa casa só

Campos curtos, como nomes e lugares, contam casas e não pontos. Para caber mais, pares ou trios de letras são
desenhados no lugar de um kanji sem uso. Regras:

- o grupo tem de ser desenhado em **todas** as fontes que mostram aquele texto: a aba do nome e o rótulo do lugar
  usam FONT8; ficha, descrições e objetivos, FONT12; partidas, FONT12T;
- os códigos são comuns aos três jogos, e quase todos os livres já foram usados;
- a montagem em português escolhe e registra os grupos em `ligas.py` e `pares.py`
  ([`release/ptbr/ferramentas/`](../release/ptbr/ferramentas/)).
