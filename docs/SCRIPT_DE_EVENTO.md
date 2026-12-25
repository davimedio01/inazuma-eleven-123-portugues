# Scripts de evento (`eve.pkb`, `evet.pkb`)

Descreve o formato do IE1 e do IE2. O que muda no IE3 está em [`IE3.md`](IE3.md).

## Contêiner PackNum

Um par de arquivos: `.pkh` (índice) e `.pkb` (dados).

| Posição no `.pkh` | Conteúdo |
|---|---|
| `0x00` | `PackNum AAAAMMDD` (16 bytes) |
| `0x10` | tamanho do `.pkh` (u32) |
| `0x12` | tipo da tabela (u16); 0 é o descrito aqui |
| `0x16` | número de entradas (u16) |
| `0x1C` | maior tamanho **armazenado**, arredondado para 16 |
| `0x30` | entradas de 12 bytes: `{id u32, posição u32, tamanho u32}` |

Depois das entradas pode haver de 0 a 12 bytes `FF`: conservar como estão. O id do evento é decimal
(`10010001`, `92010100`). Os blocos ficam alinhados a 16. Leitor: `ie123kit.nucleo.eventos.packnum`.

Cada bloco do `eve.pkb` é comprimido com **LZ10** da Nintendo (`10`, depois o tamanho em 24 bits). Leitor e
compressor: `ie123kit.nucleo.compresion.lz10`.

## Evento SSD

| Posição | Conteúdo |
|---|---|
| `0x00` | `SSD\0` |
| `0x04` | versão, `0x00030001` |
| `0x08` | tamanho total |
| `0x0C` / `0x0E` | contadores (u16) |
| `0x10` | tamanho do código, sem os 32 bytes de cabeçalho |
| `0x14` | tamanho da tabela de textos |
| `0x20` | início do código |

A tabela de textos começa em `32 + tamanho do código`. No IE1, 53 dos 1.293 eventos vêm sem a assinatura `SSD\0`,
mas com a mesma estrutura.

### Instruções

`id i16, tamanho i16, código u16, nº de argumentos u8, u8`, depois os tipos dos argumentos (4 bits cada, em
palavras de 32 bits) e os argumentos (u32). O tipo `0x3` é texto, e o valor é o **índice** na tabela de textos. O
código não muda quando o texto cresce.

### Tabela de textos

Não é uma lista separada só por NUL. Cada registro começa com:

```
u16 id da instrução, u8 número do argumento, u8 tamanho
```

`tamanho` inclui esses quatro bytes, o texto, o NUL e o preenchimento até múltiplo de quatro. O máximo é 252, o que
deixa 247 bytes de texto. **Mudar o comprimento de uma frase exige mudar esse byte.** O reinsersor antigo não
fazia isso, e daí vieram muitas falhas atribuídas ao motor.

Algumas instruções reutilizam índices: o dono anotado no registro pode não ser a única instrução que o usa.
`tools/ssd_records.py` lê e regrava os dois tipos de evento sem mudar um byte.

### Instruções com texto visível

| Código | O que mostra |
|---|---|
| `0x301d` | Fala |
| `0x301a` | Abre a caixa: quem fala e largura |
| `0x3019` | Abre a caixa com um nome escrito no próprio evento (IE3: nome oculto) |
| `0x4037` | Nome do lugar (argumento 3) |
| `0x402f` | Objetivo (IE1, argumentos 2 e 3) |
| `0x2019`, `0x201a`, `0x201c`, `0x201d` | Objetivos (IE3) |

As partidas têm o seu próprio pacote, `mch.pkb`, com o mesmo formato.

## Texto

- Codificação **Shift-JIS**. As letras com acento ocupam códigos de letras gregas ([`TIPOGRAFIA.md`](TIPOGRAFIA.md)).
- `%s` e `%d` são substituídos por nome e número. `\n` quebra a linha e `\f` muda de página no IE1 e no IE2.
- **Furigana:** `%1F`, `%2F`... marcam quantas letras recebem leitura. As leituras vêm em registros seguintes, com
  argumento 2 a 4 e o mesmo id da frase. Uma leitura por marcador.

## Correspondência com o DS

Cada texto tem um id, que é a posição da instrução no código.

- **DS (`script/sp/evet.pkb`):** `u32 tamanho` e entradas `{id u16, tipo u16, tamanho u32}` com o texto.
- **3DS (`eve.pkb`):** entradas `{id u16, argumento u8, tamanho u8}`.

Em 621 eventos do IE1 o DS tem instruções a mais, e os ids se deslocam a partir de certo ponto, mas **o padrão de
saltos entre ids consecutivos se conserva**. Alinha-se essa sequência e confere-se com textos iguais nas duas
versões, como nomes de arquivo (`tools/audit_dialogo_ids.py`: 18.343 pares).
