# Pendências

Os issues do GitHub estão desativados neste fork, então a lista fica aqui (Norma 1).

## Abertas

1. **Testar no 3DS real.** Abertura de cada jogo, menus, uma partida e alguns vídeos.
2. **Testar a história depois da primeira partida de cada jogo**, seguindo o
   [`PROTOCOLO_DE_TESTE.md`](PROTOCOLO_DE_TESTE.md).
3. **Sobras em espanhol ou japonês:** textos do jogo de treino (`PracticeGame`), uma imagem isolada (1042) e o
   rótulo "Videos". Os créditos finais do IE2 e do IE3 são os oficiais europeus, em inglês, e ficaram assim.
4. **Acentos no teclado de nomes.** O teclado do jogo não oferece as letras novas do português.
5. **Nome do lugar embaralhado ao carregar um jogo salvo de outra versão.** Some ao mudar de área. O texto
   fica gravado no salvamento com os códigos da versão antiga.
6. **Instalador fora do Windows.** O mobipeg v2.1 tem versões para Linux e macOS, mas não foi conferido se elas
   gravam os mesmos bytes. Sem isso, use `--sem-videos`.
7. **Instalador direto do jogo japonês**, sem passar pela v3.2. O pacote ficaria maior, porque teria de levar o
   que hoje vem dela.
8. **34 avisos do `ruff` em código do IE3**, herdados do projeto original (importações fora de ordem e parecidos). Os
   testes passam, mas o passo "Lint" de `toolkit.yml` falha enquanto eles não forem corrigidos.
9. **CI do GitHub parada.** Nenhum workflow rodou neste fork até 2026-12-25. Num fork, o GitHub costuma pedir que o
   dono os ative na aba Actions.

## Concluídas

- Letras do português na fonte, vistas no emulador (2026-12-24).
- Base da v3.2 conferida: 1234 arquivos de `pack-1.0` e 7 de `pack-1.4` (2026-12-24).
- Textos que a v3.2 deixou em japonês nos IE2 e IE3 (2026-12-25).
- Imagens com texto separadas e refeitas (2026-12-25).
- Vídeos com legendas em português (2026-12-25).
- Hash do mobipeg v2.1 corrigido em `tools/setup_mobipeg.ps1`: o arquivo foi trocado no GitHub depois que o
  projeto o fixou, e o novo confere com o hash publicado lá (2026-12-25).
- Documentação do repositório em português (2026-12-25).
- Primeira versão pública, v0.1.0 (2026-12-25).
- Créditos da coletânea e do IE1, tela da abertura e tela inicial da tradução em português. Estavam em `.lzs` e num
  vídeo da tela de cima, que a primeira separação de imagens não olhou (2026-12-25).
- Vídeos em português na versão pública, montados pelo instalador (2026-12-25).
