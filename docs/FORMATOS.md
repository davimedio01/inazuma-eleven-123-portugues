# Formatos dos arquivos do jogo

O que se sabe dos arquivos internos da coletânea. Os scripts de evento têm documento próprio
([`SCRIPT_DE_EVENTO.md`](SCRIPT_DE_EVENTO.md)), assim como o IE3 ([`IE3.md`](IE3.md)), os vídeos
([`MIDIA.md`](MIDIA.md)) e as fontes ([`TIPOGRAFIA.md`](TIPOGRAFIA.md)).

## ROM

- `.3ds` (NCSD) ou `.cia`, produto `CTR-P-AETJ`, title id `00040000000BB800`.
- A partição 0 (NCCH) tem o **ExeFS** (`code.bin`, ícone) e o **RomFS** (todo o resto).
- No RomFS, quase tudo está em um arquivo só, o **`archive.fa`**. Fora dele ficam `cro/` (programas) e as vozes.
- A atualização 1.4.0 (chamada de 1.1 no console) troca as `cro/`.

O jogo é uma adaptação dos três jogos de DS, por isso mistura formatos do DS com formatos do 3DS. As ferramentas para
*Inazuma Eleven GO* não servem aqui.

## `archive.fa` (assinatura `B123`)

Parecido com o ARC0/XFSA da Level-5, mas com tabelas **sem compressão** e entradas de diretório de 24 bytes. Tem
15.547 arquivos. Leitor: `ie123kit.nucleo.contenedores.fa`.

| Posição | Tipo | Campo |
|---|---|---|
| `0x00` | char[4] | `B123` |
| `0x04` | u32 | posição dos diretórios (`0x48`) |
| `0x08` | u32 | posição dos hashes de diretório |
| `0x0C` | u32 | posição das entradas de arquivo |
| `0x10` | u32 | posição dos nomes |
| `0x14` | u32 | posição dos dados |
| `0x18` / `0x1A` | u16 | número de diretórios e de hashes |
| `0x1C` | u32 | número de arquivos |

- **Diretório (24 bytes):** crc32, nº de arquivos (u16), nº de subpastas (u16), base dos nomes, primeiro arquivo,
  primeira subpasta, posição do nome.
- **Arquivo (16 bytes):** crc32, posição do nome (a partir da base), posição dos dados, tamanho.

Um arquivo que cresce pode ser gravado no fim, mudando só a posição e o tamanho da entrada. O instalador faz assim.

## O que há em cada pasta

| Caminho | Conteúdo |
|---|---|
| `font/*.bcfnt` | Fontes comuns |
| `message/jp/GameString.bin` | Textos da coletânea, em **UTF-8**, separados por NUL |
| `inazumaN/data_iz/script/` | Eventos (`eve.pkb`, `evet.pkb`) e partidas (`mch.pkb`) |
| `inazumaN/data_iz/logic/` | Tabelas: jogadores, golpes, itens, times |
| `inazumaN/data_iz/movie/` | Vídeos `.moflex` |
| `inazumaN/data_iz/pic2d`, `pic3d` | Imagens herdadas do DS |
| `inazumaN/data_iz/a_*` | Interface do 3DS, em `.arc` |
| `import/sItx*.itx` | Parâmetros de janelas; não têm texto do jogo |

`inazuma2/data_iz` é o Fire e `data_iz_blizzard`, o Blizzard. `inazuma3/data_iz` é o Spark (e o Bomber) e
`inazuma3_ogre/data_iz`, o The Ogre.

## Compressão

- **SSZL:** LZSS com janela de 4096 bytes que começa em `0xFEE`. Cabeçalho de 16 bytes: `SSZL`, um campo de 4 bytes, tamanho
  comprimido e tamanho original. O jogo carrega o arquivo num espaço próximo do tamanho original comprimido: é preciso
  comprimir de verdade. Código: `nucleo.compresion.sszl`.
- **LZ10:** o da Nintendo, nos eventos. Código: `nucleo.compresion.lz10`.
- **BLZ:** comprimido de trás para frente, no `code.bin` e nos programas de DS. Código: `nucleo.compresion.blz`.

## `.arc` (ARCV) e imagens da interface

- **ARCV:** `ARCV`, número de entradas, tamanho total e entradas de 12 bytes (posição, tamanho, crc32). Costuma vir
  dentro de um SSZL. Leitor: `nucleo.contenedores.arcv`.
- **CTPK:** textura do 3DS, em blocos de 8x8 na ordem de Morton. O leitor trata os formatos 0 a 5, 9, 11 e 13
  (ETC1A4). Leitor: `nucleo.graficos.ctpk`.
- **QNA 051:** posição das peças na tela. Cabeçalho com o número de texturas e de peças; nomes de 32 bytes; peças de
  128 bytes com o retângulo na textura (4 floats em `+0`), a posição (`+32` e `+36`, repetida em `+52` e `+56`) e o
  índice da textura (`+88`, ou `0xFFFFFFFF` sem textura). Leitor: `nucleo.graficos.qna`.

## Imagens herdadas do DS

- **PAC de 4 bits:** três partes (pontos, paleta de 16 cores e medidas). Leitor: `nucleo.graficos.pac_sprite`. Não
  mudar a paleta nem as medidas.
- **SFP (`.SPL` e `.SPD`):** índice e dados. Entradas de 16 bytes com nome, tamanho e posição em blocos de 32 bytes.
- `.SPF_` e `.pac_` são variações dos mesmos formatos.

## Tabelas do IE1 (`data_iz/logic`)

O DS e o 3DS têm os mesmos arquivos, na mesma ordem na maioria dos casos.

| Arquivo | Registro | Campos |
|---|---|---|
| `unitbase.dat` | 96 bytes, 2400 registros | nome em `+0` (16 bytes); leitura e nome curto em `+16`; descrição em `+94` (u16 × 32) |
| `unitbase.STR` | textos alinhados a 32 bytes | 1.040 descrições, de duas linhas |
| `command.dat` | 24 bytes | nome e descrição em `+16` (u16 × 32 em `command.STR`); o índice é o número do golpe |
| `item.dat` | 32 bytes | nome em `+0` (19 bytes, 9 letras); descrição em `+30` (u16 × 32) |
| `team.pkb` | 320 bytes | nome em `+0` (32 bytes) |
| `teamtitle.dat` | 16 bytes | título em `+0` |
| `games.STR` | lista | textos de menu |
| `fieldinf.dat` | | nome do campo em `+144` |

Os `.STR` têm 32 bytes de zeros no começo e depois textos separados por NUL. As tabelas do IE3 estão em
[`IE3.md`](IE3.md).

**Imagens com nomes:** na tela "VS", os nomes dos times não vêm de `team.pkb`, mas de imagens em
`a_data_replace/vs_school_name`, `pk_school_name` e `vs_stage_select`.

## Codificação

- **3DS:** Shift-JIS nos dados dos jogos; UTF-8 só na `GameString.bin`. Textos longos têm furigana
  (`[漢字/かんじ]` nas tabelas e `%NF` nos eventos).
- **DS europeu:** codificação própria: `B2` á, `BA` é, `BE` í, `C4` ó, `CA` ú, `C2` ñ, `CC` ü, `B5` ä, `A5` ¿, `DF` ¡,
  `D9` Í. Tabela em `nucleo.texto.nds_latin`.
- **Acentos no 3DS:** códigos de letras gregas com o desenho trocado ([`TIPOGRAFIA.md`](TIPOGRAFIA.md)).

## CRO (programas)

`cro/ina_main1.cro` (IE1), `ina_main2.cro` (IE2), `ina_main3ogre.cro` (IE3) e `ina_menu.cro`
(menu da coletânea).

- Os textos ficam dentro do arquivo, sem lista. A posição na memória é outra, e os ponteiros vêm da tabela de
  relocação (posição e quantidade em `+0x128`; entradas de 12 bytes).
- O valor escrito é `base do segmento + adendo`; antes de trocar bytes, conferir que nenhuma relocação os cobre.
- Não há espaço livre aproveitável ([`LICOES.md`](LICOES.md)).
- As CRO trocadas funcionam no Azahar sem mudar mais nada. A v3.2 distribui as dela do mesmo jeito.

## Pacote público em português

`diferencas.xz` e `videos.xz` guardam blocos em sequência, descritos pelo `manifesto.json`. O formato está comentado em
[`gera_pacote.py`](../release/ptbr/gera_pacote.py) e resumido em [`ESTADO.md`](ESTADO.md) e [`MIDIA.md`](MIDIA.md).
