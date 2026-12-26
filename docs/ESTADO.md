# Situação do projeto

Atualizado em 2026-12-25. Tradução feita a partir da v3.2 em espanhol de luishidalgoa e colaboradores.

## Decisões do usuário

- Tradução direta do espanhol; golpes em japonês com letras latinas; nomes da versão japonesa.
- Vozes japonesas. Imagens e vídeos também em português.
- Alvo: 3DS real. O emulador serve para testar.
- Letras do português acrescentadas à fonte ([`TIPOGRAFIA.md`](TIPOGRAFIA.md)).

## O que está pronto

| Parte | Situação |
|---|---|
| Diálogos, objetivos e nomes de quem fala | Traduzidos nos três jogos |
| Itens, golpes, jogadores, times, lugares, blog, senhas | Traduzidos |
| Textos dentro dos programas do jogo (CRO) | Traduzidos |
| Imagens com texto (menus, ajuda, títulos, placas, créditos) | Refeitas |
| Vídeos | 127 regravados com legenda ou letreiro em português; 7 iguais aos japoneses |
| Instalador e pacote público | [`release/ptbr/`](../release/ptbr/) |

## O que foi testado

- **Azahar:** do começo ao fim da primeira partida de IE1, IE2 Fire, IE2 Blizzard, IE3 Spark, IE3 Bomber e
  IE3 The Ogre, antes dos últimos ajustes de espaçamento. Depois deles, só alguns menus e falas.
- **Pacote v0.1.0:** o resultado do instalador é igual à montagem local em 15414 arquivos, e o IE2 Fire abre o
  menu no Azahar.
- **Pacote v0.2.0:** instalado com a gravação dos vídeos, com o SHA-256 final conferido. No Azahar foram vistos a tela
  inicial, a abertura, o menu e os créditos da coletânea. Os créditos finais do IE1 não foram vistos em jogo.
- **Falta:** o 3DS real e a história depois da primeira partida.

## O que está no Git e o que não está

- No Git: [`release/ptbr/`](../release/ptbr/) (instalador, geradores do pacote e cópia das ferramentas de
  montagem) e `translation/shared/glossary/ptbr_*.csv` (nomes, golpes, itens e lugares).
- Só neste computador, em `work/`: diálogos completos, imagens e vídeos (Norma 2). Veja o que guardar em
  [`GUIA_DEPLOY.md`](GUIA_DEPLOY.md#o-que-guardar-em-backup).

## Como funciona o pacote público

O pacote é uma diferença sobre a v3.2 instalada com os nomes "Occidentales" e a atualização 1.4.0.

- **Textos, imagens e programas:** `gera_pacote.py` abre os blocos comprimidos (SSZL e LZ10) antes de comparar,
  para levar só os bytes que mudaram. São uns 31 MB.
- **Vídeos:** `gera_videos.py` guarda só as legendas e os letreiros, em blocos de 2x2 pontos, uns 4 MB.
  `videos.py` desenha isso sobre os vídeos da cópia do usuário e grava de novo com o mobipeg.
- **Conferência:** `instalar.py` compara o SHA-256 da base, de cada arquivo e do resultado final.

## Versões

| Versão | Data | Conteúdo |
|---|---|---|
| `ptbr-v0.1.0` | 2026-12-25 | Textos e imagens em português; vídeos com legendas em espanhol |
| `ptbr-v0.2.0` | 2026-12-25 | Vídeos também em português, montados pelo instalador |
| `ptbr-v0.2.1` | 2026-12-25 | Crédito da versão em português na tela inicial e nos créditos |
| `ptbr-v0.3.0` | 2026-12-25 | Nomes legíveis nas falas e nas listas, ilustrações em português, vídeos com mais qualidade |
| `ptbr-v0.3.1` | publicada em 2026-12-25 | Travamentos no 3DS corrigidos, categorias dos itens do IE2, imagens em 4x opcionais no instalador |

As versões do projeto original (`v1` a `v3.2`) são em espanhol. O resumo delas está em
[`HISTORICO.md`](HISTORICO.md).
