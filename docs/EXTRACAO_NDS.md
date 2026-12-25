# Lista de verificação: do DS para o 3DS

Lições do projeto original ao trazer os textos oficiais do DS para a coletânea. A tradução em português parte da
v3.2 pronta e não precisa refazer isso. O documento serve para conferir se ficou algo sem traduzir e para entender o
código. O original está em [`HISTORICO.md`](HISTORICO.md).

## Onde está cada texto

| O quê | 3DS | DS | Como emparelhar |
|---|---|---|---|
| Falas dos eventos | `script/eve.pkb` | `script/sp/evet.pkb` | id do texto, alinhado pelo padrão de saltos |
| Falas das partidas | `script/mch.pkb` | equivalente | idem |
| Nome de quem fala (IE1) | `unitbase.dat +16` | `unitbase.dat +32` | índice |
| Nome completo | `unitbase.dat +0` | – | índice |
| Lugar no minimapa | `eve.pkb`, `0x4037`, argumento 3 | `bin/strings.txt` | texto japonês |
| Objetivos | `eve.pkb`, `0x402f` | última linha do evento | evento |
| Campos | `fieldinf.dat +144` | `fieldinf.dat` | índice |
| Títulos e contatos | `rpgtitle.STR`, `JinmyakuData.dat` | equivalentes | índice |
| Textos dos programas | `cro/*.cro` | `bin/` | citação no código |
| Teclado (IE1) | `fcode0/1/2.txt` e texturas | – | grade de 20x20 pontos |
| Teclado (IE2) | `MMName.SPF_`, `MMProfd.SPF_` | – | os `fcode*.txt` soltos não são lidos |
| Imagens de menu | `.arc` (ARCV, SSZL) com CTPK | `pic3d/sp/*`, `pic2d/**` | célula do atlas |
| Imagens herdadas do DS | `pic3d/*.SPD/SPL/pac_` | `pic3d/sp/*` | nome do pacote |

## O que costuma ficar para trás

- Falas das peladas em `mch.pkb`.
- Eventos protegidos: criar jogo e tutorial.
- Nomes de NPCs genéricos: alunos, professores, torcedores.
- Nome completo do jogador, usado na tela de formação.
- Textos das CRO: caixa do jogo salvo, janela do time, táticas, loja, números de capítulo.
- Imagens fora dos `.arc`: fundos `.lzs`, balões de partida, placas de escola, botões Sim e Não.
- Posições pintadas no campo (GK, DF, MF, FW).
- As 71 capturas das telas de ajuda (`help_b/data/ie02_tt*.arc`) e as páginas de ajuda do IE1.
- Letreiros dentro dos vídeos: placares, lousas, logotipos.
- Cópias da mesma textura em outros arquivos.

## Regras que valem sempre

- **Medir** cada texto contra o espaço da tela dele. Os limites estão em [`LICOES.md`](LICOES.md).
- Colocar cada peça no retângulo QNA, com o alinhamento e a largura do japonês, e olhar também o estado
  "pressionado".
- Imitar o estilo do original, com contorno e degradê.
- Apóstrofo, aspas e hífen podem não ter desenho na fonte daquela tela.
- Ver cada prévia de imagem antes de montar.
- Conferência por programa não substitui ver no jogo.
