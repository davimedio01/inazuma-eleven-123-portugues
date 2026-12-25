# Protocolo de teste no jogo

Instrução explícita do usuário do projeto original (2026-09-05). Faz parte dos critérios de aceitação e vale para
as sessões seguintes. Neste fork, aplica-se aos três jogos.

**Quem joga:** quando o usuário está testando, ele controla e o agente observa a tela e os registros, diagnostica
e prepara as correções, sem enviar comandos ao emulador. O agente só joga quando o usuário pedir, como em
2026-12-25, quando pediu o teste até a primeira partida de cada jogo.

## Percurso e qualidade exigida

- Testar a história desde um jogo novo até a primeira pelada (IE1) ou a primeira partida (IE2 e IE3).
- As caixas de diálogo não podem ter defeitos: texto cortado ou fora da caixa, letras erradas, sobreposições,
  restos de furigana, páginas vazias inesperadas ou códigos visíveis.
- Falar com vários NPCs, começando pelos que já tiveram falhas e pelos que parecerem suspeitos.
- No IE1, olhar com atenção as conversas de abertura, a área do clube e o NPC do tutorial (evento 81000040),
  quando estiverem acessíveis.
- Ver pelo menos a abertura e um vídeo da história: imagem deitada certa, legenda em português, sincronia.

## Ciclo de falha, correção e repetição

1. Identificar a montagem e a ROM de base pelos hashes; anotar a configuração e a versão do emulador.
2. Na primeira falha gráfica, de diálogo, de NPC, travamento ou fechamento, PARAR o avanço. Não seguir jogando
   para juntar outras falhas.
3. Registrar a cena, o NPC, as últimas ações, o esperado e o observado, a montagem, a captura e o registro da
   sessão. Acrescentar o número do evento e o PC, se der para obter.
4. Diagnosticar e corrigir a causa. Não dar por resolvido só porque um PC sumiu, outra falha apareceu antes ou uma
   validação estática passou.
5. Repetir as ações que provocaram a falha com a montagem corrigida. Conferir a conversa inteira, a passagem das
   páginas, o fechamento da caixa e a volta do controle.
6. Só continuar depois disso. Se não der para corrigir, informar exatamente o que está bloqueando.

Nunca carregar save states de outra montagem. Usar um jogo novo para mudanças na introdução. Um salvamento comum
pode ajudar, desde que identificado, mas não substitui o teste desde o começo. Guardar os registros antes de
reabrir o Azahar.

## Como relatar

Separar o que foi verificado por programa do que foi visto no jogo. Dizer até onde se chegou, os NPCs
verificados, as falhas encontradas e as repetições que passaram. Não chamar de estável uma montagem que não
completou o percurso.

## Lista curta por jogo

- [ ] Menu da coletânea e tela de título
- [ ] Jogo novo, nome do time e primeira conversa
- [ ] Menu de campo: itens, golpes, ficha de um jogador, ajuda
- [ ] Loja ou ponto de recuperação
- [ ] Primeira partida inteira, com um golpe e a tela de resultado
- [ ] Salvar, fechar, abrir e carregar
