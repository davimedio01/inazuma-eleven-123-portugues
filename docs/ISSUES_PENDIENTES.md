# Issues pendentes de criar no GitHub

`gh` não está instalado nesta máquina (Norma 1).

1. **Acrescentar as letras do português à fonte.** Código e testes prontos; falta ver no jogo.
   Ver `docs/FONTE_PTBR.md`.
2. **Obter a base que a v3.2 exige.** O jogo na pasta é a revisão v2.5.0 (TMD 2128): 1229 dos 1234
   arquivos de `pack-1.0` conferem, mas `archive.fa` (1307938976 bytes, esperado 1307772544) e quatro
   CRO não. As CRO da atualização 1.4.0 conferem com `pack-1.4`. Sem o `archive.fa` certo, o
   xdelta da v3.2 falha já na primeira janela e o espanhol não pode ser extraído.
