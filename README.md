# Inazuma Eleven 1·2·3!! Endou Mamoru Densetsu em português do Brasil

Tradução de fãs, gratuita e não oficial, da coletânea de Nintendo 3DS que só saiu no Japão.
Traz os três jogos: Inazuma Eleven, Inazuma Eleven 2 (Fire e Blizzard) e Inazuma Eleven 3 (Spark,
Bomber e The Ogre).

**Aqui não há ROMs nem arquivos do jogo.** O pacote leva só as diferenças da tradução, e você usa a
sua própria cópia. Veja [`LEGAL.md`](LEGAL.md).

## O que está em português

- Diálogos, objetivos, menus, itens, telas de ajuda e imagens com texto dos três jogos.
- Legendas e letreiros dos vídeos, a partir da v0.2.0.

O que foi mantido em japonês, por escolha:

- **Vozes:** a dublagem original.
- **Nomes:** os da versão oriental (Endou Mamoru, Gouenji Shuuya, Raimon).
- **Golpes:** em japonês com letras latinas (God Hand, Fire Tornado, Koutei Penguin 2-gou).

## Como jogar

Baixe a versão mais nova em
[Releases](https://github.com/davimedio01/inazuma-eleven-123-portugues/releases) e siga o `LEIA-ME.txt`
do pacote. Você vai precisar de:

- a sua cópia japonesa do jogo, descriptografada, em `.3ds` ou `.cia`, e a atualização 1.1 (arquivo 1.4.0);
- a [tradução em espanhol v3.2](https://github.com/luishidalgoa/inazuma-eleven-123-spanish/releases/tag/v3.2),
  que serve de base;
- Python 3.10 ou mais novo.

Funciona no 3DS com Luma3DS e no emulador Azahar. O passo a passo, com os erros mais comuns, está no
[guia de montagem, instalação e publicação](docs/GUIA_DEPLOY.md).

## Situação

Os textos, as imagens e os vídeos dos três jogos estão traduzidos. Em emulador, a tradução foi jogada até o
fim da primeira partida de cada jogo. **Faltam testar o 3DS real e o resto da história.** Detalhes em
[`docs/ESTADO.md`](docs/ESTADO.md) e [`docs/PENDENCIAS.md`](docs/PENDENCIAS.md).

## Para quem quer mexer

| Quero... | Documento |
|---|---|
| Montar, instalar ou publicar uma versão | [`docs/GUIA_DEPLOY.md`](docs/GUIA_DEPLOY.md) |
| Corrigir um texto ou relatar um erro | [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) |
| Preparar o ambiente e entender o código | [`docs/DESENVOLVIMENTO.md`](docs/DESENVOLVIMENTO.md) |
| Conhecer os formatos do jogo | [`docs/FORMATOS.md`](docs/FORMATOS.md) |
| Saber o que já foi tentado e não funciona | [`docs/LICOES.md`](docs/LICOES.md) |
| Trabalhar com uma IA no projeto | [`CLAUDE.md`](CLAUDE.md) e [`AGENTS.md`](AGENTS.md) |

O código das ferramentas (`tools/`) continua em espanhol, porque vem do projeto original e assim é mais
fácil receber as correções dele.

## Créditos

- Projeto original em espanhol, base técnica e texto de origem: **luishidalgoa**, com **TitoGalan** e
  colaboradores ([repositório](https://github.com/luishidalgoa/inazuma-eleven-123-spanish)).
- Versão em português: **davimedio01**.
- Conversor de vídeo [mobipeg](https://github.com/quatric/mobipeg): **quatric**.
- Outras ferramentas: [`tools/README.md`](tools/README.md).

Sem relação com a LEVEL-5 nem com a Nintendo. As marcas e o conteúdo do jogo são dos seus donos.
