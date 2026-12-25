# Arquitetura do projeto

A coletânea *Inazuma Eleven 1·2·3!! Endou Mamoru Densetsu* é **um único jogo de 3DS** (`archive.fa` e os
programas `ina_*.cro`) que contém três jogos: IE1, IE2 (Fire e Blizzard) e IE3 (Spark, Bomber e The Ogre). Por
isso cada pasta se divide em:

- `shared/`: o que pertence à coletânea inteira (base 3DS, montagens, versões, ferramentas, glossário comum).
- `ie1/`, `ie2/`, `ie3/`: o que é próprio de cada jogo.
- Dentro de `ie2/` e `ie3/`, uma subpasta por versão para o que difere, e `shared/` para o que é comum. Os
  nomes das subpastas e dos módulos vêm do projeto em espanhol:

| Nome no código | Versão |
|---|---|
| `tormenta_de_fuego` | IE2 Fire |
| `ventisca_eterna` | IE2 Blizzard |
| `rayo_celeste` | IE3 Spark |
| `fuego_explosivo` | IE3 Bomber |
| `amenaza_del_ogro` | IE3 The Ogre |

## Árvore

```
release/ptbr/                 instalador, geradores do pacote e notas das versões em português
  ferramentas/                cópia dos programas de montagem (rodam a partir de work/)
release/, patch/              material das versões antigas em espanhol
translation/shared/glossary/  glossários; os do português são ptbr_*.csv
docs/                         documentação

tools/                        ferramentas (linha de comando; ver tools/README.md)
  src/ie123kit/               pacote (pip install -e tools[dev])
    nucleo/                   comum: compressão, contêineres, gráficos, fontes, texto, eventos, mídia
    juego_principal/          menu da coletânea
    ie1/  ie2/  ie3/          o que é de cada jogo
    _legado/                  fachadas dos scripts antigos e quarentena (--legado-lo-se)
  tests/                      unidad, arquitectura, compat, requiere_rom
  _archivo/                   scripts aposentados; não são importáveis
  <nome>.py                   atalhos para ie123kit
  dialogue_typography.py, font_patch.py, dialogue_lock.py,
  build_ie1_probe.py, build_ui_revision.py   congelados do bloqueio v20

work/                         ignorada pelo Git
  shared/
    base_3ds/                 jogo japonês 1.0 extraído. Não se apaga.
    base_3ds_update/          atualização 1.4.0 extraída
    release_v32/              v3.2 em espanhol, base da montagem
    levantamento/             textos, imagens e vídeos em português e programas de montagem. Não se apaga.
    teste_pt/                 montagens, emulador de teste e pacotes gerados
    herramientas/             mobipeg, gh, ambiente de testes
  ie1/ ie2/ ie3/              camadas do projeto em espanhol, quando existirem
```

## Camadas do projeto em espanhol

O projeto original constrói cada versão somando camadas em `work/<jogo>/capas/<tema>/<linha>/`, com a versão
vigente sem número e as antigas em `historial/<tema>/vNN_<linha>/`. As montagens se chamam `probe_ie1_vNN` e
ficam em `work/shared/candidatas/`. Este fork não recebeu essas camadas: a montagem em português parte do
resultado pronto da v3.2. A descrição serve para ler o código e as [lições](LICOES.md), que citam esses caminhos.

## Regras

1. **Nada novo na raiz de `work/`.** O que é de um jogo vai na pasta dele; o que é da coletânea, em
   `work/shared/`. Testes soltos ficam numa pasta temporária.
2. Um `archive.fa` contém os três jogos. Por isso as montagens ficam em `work/shared/`.
3. O código novo não calcula a raiz com `parents[N]`: usa `find_root` (`ie123kit.nucleo.config.raiz`) ou a
   variável `IE123_ROOT`.
4. **Antes de montar**, ter pelo menos 4 GB livres. **Ao instalar**, conferir o hash do `archive.fa` copiado.
   **Depois**, apagar o que sobrou, seguindo o [`AGENTS.md`](../AGENTS.md).

## Regras de importação do ie123kit

1. `nucleo` não importa nenhum jogo.
2. Um jogo não importa outro.
3. `ie2.<versão>` e `ie3.<versão>` só importam o `comun` do próprio jogo, além do `nucleo`.
4. `_legado` é só fachada: o código do pacote não depende dele.
5. Em `src/` não há `parents[N]` nem caminhos de uma máquina.
6. Importar um módulo não tem efeitos (nem leitura e escrita, nem `print`, nem `sys.exit`).
7. Os atalhos de `tools/` são apelidos puros de `sys.modules`. Os 5 congelados nunca são copiados para o pacote.

Os testes de `tools/tests/arquitectura` verificam essas regras, e a CI
([`toolkit.yml`](../.github/workflows/toolkit.yml)) os executa no Windows e no Ubuntu.

## Dado derivado: `usearch.dat`

`usearch.dat` é a busca por nome (Olheiro, no IE1 e no IE2, e listas do Registro, no IE3). Ele **deriva** do nome do
jogador em `unitbase.dat`: quem muda um nome precisa atualizar os dois.

- **IE1 e IE2** (registros de 48 bytes): o nome em letras latinas, de até 8 letras de largura cheia, vai em `+0x10`. Não
  tocar em `+0x00`: a lista "Por nome" lê o kana dali para separar as linhas.
- **IE3** (registros de 44 bytes): o nome curto vai em `+0x00`, com a ordem alfabética de cada aba.

A montagem em português já faz isso (`monta_tab1.py` e `monta_tab23.py`). No `ie123kit`, a regra vive em
`nucleo.registros.usearch`, `ie3.comun.usearch_sincronia` e `servicio.sincronia_usearch`. `verificar` e `instalar`
recusam uma candidata fora de sincronia. No IE1 e no IE2, a conferência precisa da tabela de grupos de letras do projeto
em espanhol, que não existe neste computador; sem ela o erro é `USEARCH_SIN_DECODIFICADOR`.

## Limpeza

`python tools/limpiar_work.py --auto` apaga só caches, temporários de montagem e cópias antigas da montagem instalada, e
nunca algo mexido há menos de uma hora. `--informe` lista, sem apagar, os `.fa` e ROMs grandes esquecidos.


`python tools/limpiar_work.py` lista o que sobra da montagem do projeto em espanhol e, com `--borrar`, apaga. Leia
a lista antes: ele não conhece as pastas deste fork.
