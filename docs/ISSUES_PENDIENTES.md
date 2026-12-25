# Issues pendentes de criar no GitHub

`gh` não está instalado nesta máquina (Norma 1).

1. **Acrescentar as letras do português à fonte.** Código e testes prontos; falta ver no jogo.
   Ver `docs/FONTE_PTBR.md`.
2. **Base da v3.2: resolvido em 2026-12-24.** Com o jogo na versão 1.0 conferem os 1234 arquivos de
   `pack-1.0`, e com a atualização 1.4.0 os 7 de `pack-1.4`. O `archive.fa` gerado confere com o manifesto.
3. **Traduzir o que a v3.2 deixou em japonês.** Cerca de 650 falas de IE2 (133 eventos), cerca de 190
   literais de `ina_main3ogre.cro`, `games.STR`, `ClearCondition.dat` e `OpenCondition.dat` de IE3 e Ogre.
   Antes, verificar quais aparecem no jogo.
4. **Separar as imagens com texto.** A v3.2 altera cerca de 7800 `.arc`, `.pac_`, `.SPF_` e `.lzs`;
   falta saber quais têm letras e quais só foram recomprimidos.
5. **Vídeos com legendas em português (decidido em 2026-12-24, em andamento).** Áudio japonês mantido.
   As legendas são queimadas sobre o `.moflex` japonês, na faixa preta (linhas 206 a 239), e o vídeo é
   regravado com o mobipeg v2.1 x86 e o byte de layout 0x16. Dos 140 vídeos, 106 têm falas e 4 são trailers
   com letreiros; os outros 30 não têm legenda (12 cenas mudas, 2 delas com placares, e 18 vinhetas).
6. **Hash do mobipeg.** O `mobipeg-windows-x86.zip` da v2.1 foi trocado no GitHub depois que o projeto o
   fixou: hoje o SHA256 é `168e0cb0…ca17a`, e `tools/setup_mobipeg.ps1` espera `0558027C…2D770`, então o
   script recusa o arquivo atual. O zip novo confere com o hash publicado no GitHub.
7. **Primeira versão pública em português (v0.1.0).** Pacote de diferenças em `release/ptbr/`. Estado das
   anteriores em 2026-12-25: 1, 3, 4 e 5 concluídas na montagem de teste 3.
8. **Vídeos na versão pública.** Regravados em português, mas não distribuíveis. Estudar um passo no
   instalador que ponha as legendas nos vídeos da cópia do próprio usuário.
9. **Testar no 3DS real e depois da primeira partida de cada jogo.**
