# Pendências

Os issues do GitHub estão desativados neste fork, então a lista fica aqui (Norma 1).

## Abertas

1. **Testar no 3DS real.** Os menus dos três jogos foram abertos em 2026-12-25. Faltam uma partida de cada jogo e
   alguns vídeos.
2. **Testar a história depois da primeira partida de cada jogo**, seguindo o
   [`PROTOCOLO_DE_TESTE.md`](PROTOCOLO_DE_TESTE.md).
3. **Sobras em espanhol ou japonês:** textos do jogo de treino (`PracticeGame`), uma imagem isolada (1042) e o
   rótulo "Videos", o guia de operação e as telas de
   ligação com o celular e o filme (a v3.2 também deixou em japonês). Os créditos finais do IE2 e do IE3 são os oficiais europeus, em inglês, e ficaram assim.
4. **Acentos no teclado de nomes.** O teclado do jogo não oferece as letras novas do português.
5. **Nome do lugar embaralhado ao carregar um jogo salvo de outra versão.** Some ao mudar de área. O texto
   fica gravado no salvamento com os códigos da versão antiga.
6. **Instalador fora do Windows.** O mobipeg v2.1 tem versões para Linux e macOS, mas não foi conferido se elas
   gravam os mesmos bytes. Sem isso, use `--sem-videos`.
7. **Instalador direto do jogo japonês**, sem passar pela v3.2. O pacote ficaria maior, porque teria de levar o
   que hoje vem dela.

8. **"i" colado na tela Extras > Recordes** ("Raimon", "Time bagunçado"). Esse menu não compensa o recuo das letras
   da FONT12, e os textos vêm do salvamento de cada jogo. Nos títulos do Museu isso foi resolvido com letras próprias
   (`museu.py`).

9. **Limpeza de vídeo com IA no pacote público.** Hoje ela só existe na montagem local (`limpa_videos.py`). Para o
   instalador, teria de ser opcional e aceitar um resultado diferente em cada placa de vídeo.

10. **Letras que somem nos nomes da tela de cima em Inventário > Itens do IE2** ("Someoka R go", "Kidou Yuu"). A linha
    pequena mostra o nome inteiro. Falta comparar com a v3.2 e achar o limite da tela.

## Concluídas

- Travamentos no 3DS real: menus com o nome completo no IE1 e "Recordes" no IE3, confirmados no console
  (2026-12-25). Causas em [`LICOES.md`](LICOES.md).
- Categoria de 552 itens do IE2 apagada pela gravação dos nomes, que deixava a lista de uniformes vazia, e marcas de
  `schinfo.dat` no IE1 (2026-12-25).
- Opção de imagens em 4x para o Azahar no instalador, geradas no computador de quem instala (`imagens.py`,
  2026-12-25). Sai na próxima versão publicada.
- 140 vídeos limpos com IA para a montagem local, dentro dos limites do 3DS, e logotipo do IE2 Fire em letras latinas
  nas prévias de capítulo (2026-12-25).
- Pacote de imagens em alta para o Azahar (`hd_lista.py` e `hd_gera.py`, 2026-12-25).
- 24 imagens que ainda estavam em espanhol, achadas comparando todas as texturas com as da v3.2: teclado de nomes do
  IE1, "Datos", "Nuevo", "Intercambio", "Reproducir", avisos e telas de conexão do Ogre (`audita_img.py`,
  `img_resto.py`, 2026-12-25).
- Nomes compridos legíveis na aba da fala dos três jogos (2026-12-25).
- Nomes em japonês ou espanhol nas listas e nas buscas de jogadores (2026-12-25).
- Ilustrações da história, placas do minimapa, barras de treino e logotipo do álbum que ainda estavam em espanhol
  (2026-12-25).
- Títulos das músicas do Museu com as letras no lugar e nomes de times iguais no botão e na lista (2026-12-25).
- Conferência de todos os nomes de jogador dos três jogos (`audita_nomes.py`), nome completo separado nas fichas do
  IE2 e nome completo dos convidados do Professor Layton na galeria (2026-12-25).
- Vídeos regravados com mais qualidade (2026-12-25).
- Crédito de davimedio01 na tela inicial e nos créditos da coletânea, versão 0.2.1 (2026-12-25).
- Letras do português na fonte, vistas no emulador (2026-12-24).
- Base da v3.2 conferida: 1234 arquivos de `pack-1.0` e 7 de `pack-1.4` (2026-12-24).
- Textos que a v3.2 deixou em japonês nos IE2 e IE3 (2026-12-25).
- Imagens com texto separadas e refeitas (2026-12-25).
- Vídeos com legendas em português (2026-12-25).
- Hash do mobipeg v2.1 corrigido em `tools/setup_mobipeg.ps1`: o arquivo foi trocado no GitHub depois que o
  projeto o fixou, e o novo confere com o hash publicado lá (2026-12-25).
- Documentação do repositório em português (2026-12-25).
- Os 34 avisos do `ruff` no código do IE3, que faziam falhar o passo "Lint" da CI (2026-12-25).
- Primeira versão pública, v0.1.0 (2026-12-25).
- Créditos da coletânea e do IE1, tela da abertura e tela inicial da tradução em português. Estavam em `.lzs` e num
  vídeo da tela de cima, que a primeira separação de imagens não olhou (2026-12-25).
- Vídeos em português na versão pública, montados pelo instalador (2026-12-25).
