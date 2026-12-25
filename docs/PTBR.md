# Tradução em português do Brasil

Feita a partir da tradução em espanhol v3.2 de luishidalgoa e colaboradores.

## Decisões

- Tradução direta do espanhol; golpes em japonês com letras latinas; nomes japoneses (Endou Mamoru).
- Vozes japonesas.
- Letras do português: [`FONTE_PTBR.md`](FONTE_PTBR.md).

## O que fica no repositório

- [`release/ptbr/`](../release/ptbr/): instalador, gerador do pacote e ferramentas de montagem.
- `translation/shared/glossary/ptbr_*.csv`: nomes, golpes, itens e lugares.

Os diálogos completos, as imagens e os vídeos ficam só em `work/`, fora do Git (Norma 2).

## Pacote público

```
python release/ptbr/gera_pacote.py ROMFS_V32 ROMFS_PT SAIDA
```

`ROMFS_V32` é a v3.2 com nomes "Occidentales" e a atualização 1.4.0. O gerador abre os blocos SSZL e
LZ10 antes de comparar, para levar só os bytes que mudaram. Os `.moflex` ficam de fora: um vídeo
regravado é o vídeo do jogo inteiro. `instalar.py` confere o SHA-256 da base e do resultado.

Conferido na v0.1.0: o resultado do instalador tem os mesmos 15414 arquivos da montagem de teste 3; os
133 vídeos alterados ficam como na v3.2. As CRO são idênticas.

## Testes

- Azahar: do começo ao fim da primeira partida de IE1, Fire, Blizzard, Spark, Bomber e Ogre, antes dos
  últimos ajustes de espaçamento. Depois deles, só alguns menus e falas.
- O pacote v0.1.0 instalado abre o menu do IE2 Fire no Azahar.
- Falta: 3DS real e o resto da história.
