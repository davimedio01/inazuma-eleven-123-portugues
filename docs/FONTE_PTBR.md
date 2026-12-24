# Letras do português na fonte

Autorizado pelo usuário em 2026-12-24. O bloqueio v20 continua valendo para caixa, tamanho,
espaçamento, quebra de linha e para os cinco arquivos congelados: nada disso mudou.

- `ie123kit.nucleo.fuentes.glifos_pt`: desenha 31 letras em FONT12, FONT12T e FONT8.
- `ie123kit.nucleo.texto.portador_pt`: converte o texto para os códigos dessas letras.

## Códigos

Os 15 códigos do espanhol (U+0391 a U+039F) não mudam. Os 16 novos:

| Letra | ã | õ | â | ê | ô | à | ç | Ã | Õ | Â | Ê | Ô | À | Ç | ª | º |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| U+ | 03B1 | 03B2 | 03B3 | 03B4 | 03B5 | 03B6 | 03B7 | 03B8 | 03B9 | 03BA | 03BB | 03BC | 03BD | 03BE | 03BF | 03C0 |
| SJIS | 83BF | 83C0 | 83C1 | 83C2 | 83C3 | 83C4 | 83C5 | 83C6 | 83C7 | 83C8 | 83C9 | 83CA | 83CB | 83CC | 83CD | 83CE |

Nenhuma letra grega apareceu na varredura dos textos japoneses dos três jogos (`eve*.pkb`, `.STR`,
`.dat`, `.txt`), das CRO e do `code.bin`. A varredura é heurística e não cobre textos em imagens.

## Uso

```
python -m ie123kit.nucleo.fuentes.glifos_pt work/shared/fuentes_jp/font work/shared/fuentes_pt/estreita
python -m ie123kit.nucleo.fuentes.glifos_pt work/shared/fuentes_jp/font work/shared/fuentes_pt/larga --largura-cheia
```

A entrada são as fontes japonesas originais. Só os 31 glifos mudam. í e Í ficam alguns pixels
mais largos que o i, para o acento não ser cortado.

## Limites

- Ainda não foi visto no jogo, nem em emulador nem no console.
- **Conflito com a v3.2 (conferido em 2026-12-24).** A v3.2 usa três dos códigos novos para grupos
  de letras em FONT12: U+03B6 = "l. 1", U+03BB = "ño" e U+03BD = "pr" (e também U+03C6 = "us", fora da nossa faixa). A versão com nomes
  originais usa ainda U+03B1 = "Ū" (outros macrons em U+03A1 e U+03A3 a U+03A9). Textos da v3.2 não podem
  ser copiados em bytes para uma ROM com esta fonte: decodificar e codificar de novo com `portador_pt`.
- O ASCII estreito de FONT12T já vem com pixels escuros no meio do traço na fonte japonesa.
