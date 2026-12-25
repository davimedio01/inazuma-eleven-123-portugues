# Glossários

Tabelas de **termos curtos**, para manter a tradução coerente. Não contêm diálogos nem descrições
(ver [`LEGAL.md`](../../../LEGAL.md)).

## Português: os que valem

Colunas `japones,portugues`. São gerados a partir da montagem, então mostram o que está no jogo.

| Arquivo | Termos | Conteúdo |
|---|---|---|
| `ptbr_nomes.csv` | 2677 | Jogadores e personagens, com o nome japonês em letras latinas |
| `ptbr_itens.csv` | 541 | Itens |
| `ptbr_golpes.csv` | 401 | Golpes, em japonês com letras latinas; táticas simples em português |
| `ptbr_lugares.csv` | 357 | Lugares do mapa |

Regras de escrita:

- sobrenome antes do nome, como no original (円堂　守 → Endou Mamoru);
- vogais longas com "ou" e "uu" (豪炎寺修也 → Gouenji Shuuya);
- golpes com nome em inglês ficam em inglês (ゴッドハンド → God Hand).

Quando o jogo tem pouco espaço, a tela pode mostrar uma forma mais curta que a da tabela.

## Espanhol: referência do projeto original

Colunas `idx,japones,espanol_oficial`, com os nomes europeus do DS. Servem para achar a que personagem ou golpe um
texto em espanhol se refere.

| Arquivo | Conteúdo |
|---|---|
| `jugadores.csv` | Jogadores do IE1 |
| `equipos.csv`, `titulos_equipo.csv` | Times e títulos |
| `tecnicas.csv` | Golpes |
| `objetos.csv` | Itens |
| `menus.csv` | Menus |

Também existe `translation/ie2/glossary/`, com os termos do IE2. Foram gerados por
[`tools/build_glossary.py`](../../../tools/build_glossary.py).
