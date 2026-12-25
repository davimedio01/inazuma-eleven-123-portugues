# Inazuma Eleven 3: o que é diferente

Resumo da investigação do projeto original (setembro de 2026). Os relatórios completos estão em
[`HISTORICO.md`](HISTORICO.md).

## Organização

- As três versões usam o mesmo programa, `cro/ina_main3ogre.cro`. O nome não significa que seja só do The Ogre.
- Spark usa `inazuma3/data_iz` e The Ogre, `inazuma3_ogre/data_iz`.
- **Bomber não tem textos próprios.** O `MCSFILE.TXT` dele aponta para os scripts do Spark, e o jogo escolhe o
  caminho durante a execução. Mudar uma fala do Spark pode mudar o Bomber.
- Os vídeos da história ficam na pasta do The Ogre.

## Diálogos em `evet.pkb`

O IE3 separa o código (`eve.pkb`, eventos SSD em LZ10) dos textos (`evet.pkb`, sem compressão). Cada bloco do
`evet` é a mesma lista de registros do SSD, com id e argumento sempre zero. Em japonês, depois de cada fala vêm as
leituras do furigana.

**A ligação entre os dois é a citação `@posição,tamanho`**, guardada como primeiro texto da instrução `0x301d`. Os
números são **bytes** desde o começo do bloco do `evet`. Não são coordenadas de tela, como se pensou no começo.

O jogo lê assim (posições em `ina_main3ogre.cro`):

1. `0x408A8` carrega o evento; `0x186AF8` procura o id no `.pkh`.
2. `0x4F05C` trata a `0x301d`: verifica o `@`, lê os dois números e soma o primeiro ao começo do bloco.
3. `0x267A68` posiciona e lê os bytes.
4. Cada argumento do tipo texto consome um registro, avançando pelo byte de tamanho.

Cada fala resolve a sua própria citação. Por isso, **se um registro muda de tamanho, todas as citações seguintes do
evento precisam ser refeitas**. Quem faz isso é `ie123kit.ie3.comun.referencias`.

### Limites

| Elemento | Limite |
|---|---|
| Registro | 252 bytes no total; 247 de texto |
| Leitura de um grupo (fala e leituras) | 1024 bytes |
| Texto depois de expandir `%s` | 512 bytes com o NUL |
| `%s` | 31 bytes com o NUL à parte |
| Trocas de cor `%C` | 15 por fala |
| Páginas | Não acrescentar `\f` ([`LICOES.md`](LICOES.md)) |

### Particularidades

- Alguns registros têm de 1 a 3 bytes de lixo depois do NUL. Ler até o primeiro NUL é o correto. O leitor estrito do
  IE1 recusa 84 % desses blocos; o do IE3 é `ie123kit.ie3.comun.ssd`.
- Há 5 falas por versão guardadas no próprio SSD (evento 35010300).
- No The Ogre, o evento 90000002 cita um bloco que não existe. Não mexer.
- `0x3070`, `0x402f` e parecidos são textos internos, não aparecem na tela. As senhas secretas usam `0x7011`.

## Tabelas

| Arquivo | Estrutura |
|---|---|
| `command.dat` | 512 linhas de 36 bytes; nome em `+0x18` e descrição em `+0x1A`, u16 × 32 em `command.STR` |
| `item.dat` | descrição em `+0x2A`, u16 × 32 em `item.STR` |
| `unitbase.dat` | linhas de 0x68 bytes; nome curto em `+0x1C` (16 bytes); descrição em `+0x66`, u16 × 32 em `unitbase.STR` |
| `unitbase_npc` | linhas de 0x50 bytes; nome curto em `+0x10` |
| `teamtitle.dat` | 20 linhas de 32 bytes; o título copia no máximo 25 bytes |
| `BattleRouteTitle.dat` | linhas de 33 bytes: id e texto |
| `ClearCondition.dat`, `OpenCondition.dat` | linhas de 81 bytes: id e texto |

Na versão europeia as descrições de `unitbase.STR` usam × 256 em vez de × 32.

## Interface

- A aba do nome desenha com FONT8. O limite de 64 pontos fazia a oitava letra pular de linha; a correção está em
  `ie3/comun/limite_nombre.py`.
- A janela de diálogo é ampliada mudando três constantes da CRO ([`LICOES.md`](LICOES.md)).
- As tabelas de ponteiros da CRO estão zeradas no arquivo: para segui-las, é preciso ler a tabela de relocação
  (entradas de 12 bytes; 40.030 no total).

## Versões europeias

Os jogos europeus de 3DS usam o mesmo contêiner, com uma pasta por idioma (`es/`, `en/`, `it/`). A codificação
continua Shift-JIS, com as letras acentuadas no lugar do katakana estreito. A tabela está em `font/CodeTable.bin`.
