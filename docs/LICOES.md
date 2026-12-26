# Lições: o que NÃO funciona, e por quê

> **Leia antes de mexer em `tools/reinsert.py`, no furigana, nos limites de texto ou nas CRO.**
> Cada caminho marcado com ❌ foi testado **em emulador** e FALHOU. Não repita. Cada linha custou uma montagem de
> cerca de 15 minutos e um teste do usuário.

Traduzido e condensado do documento em espanhol do projeto original, cujo código ainda cita a numeração ❌#1 a
❌#17. O texto completo, com toda a história de cada tentativa, está no
[`HISTORICO.md`](HISTORICO.md). Quando este documento diz "confirmado", foi no projeto original, salvo indicação.

## O que vale hoje, em resumo

- O diálogo do IE1 e do IE2 vive em `eve.pkb`, em eventos SSD. O código do evento cita cada texto **pelo índice**,
  não pela posição. Por isso o texto pode crescer, desde que se atualize o **byte de tamanho de cada registro**
  (ver [`SCRIPT_DE_EVENTO.md`](SCRIPT_DE_EVENTO.md)). As falhas antigas ao crescer vinham de não atualizar esse
  byte e de "corrigir" índices como se fossem posições.
- O diálogo do IE3 vive em `evet.pkb` e é citado **por posição em bytes**, na forma `@posição,tamanho` dentro do
  `eve`. Se um registro muda de tamanho, todas as citações seguintes têm de ser refeitas (ver [`IE3.md`](IE3.md)).
- Em português não se usa furigana. Os marcadores `%NF` saem junto com as leituras correspondentes, sem deixar
  sobras de nenhum dos dois lados.
- Mudar um valor fixo no lugar, numa CRO, funciona, se nenhuma entrada de relocação cobre aqueles bytes. **Pôr
  código novo nos "espaços vazios" não funciona** (ver abaixo).
- O motor quebra a linha **por número de letras**, não por largura.

## ❌ Código novo nos espaços vazios

- **CRO (`ina_main1.cro`, arquivo `0x50E14`):** parece espaço livre, mas é área de **relocação**. O carregador
  escreve por cima e o jogo fecha em `0xAD9E1C`. A conclusão antiga de que "o remendo do ruby funciona" era falsa:
  o jogo fechava antes de chegar lá.
- **`code.bin`:** os trechos de zeros são dados que o jogo lê. Usá-los dá tela preta. Aumentar o `.code` faz o
  Azahar fechar ao carregar. Saltar do `code.bin` para a CRO falha, porque ela é carregada cerca de 30 segundos
  depois.
- Os scripts que faziam isso (`patch_cro.py`, `patch_code.py`) estão em `tools/_archivo/` e não devem ser usados.

O que funciona: trocar uma instrução ou constante **no próprio lugar**, reaproveitar instruções comprovadamente
mortas dentro do mesmo segmento, e verificar sempre a tabela de relocação.

## ❌ Diálogo e furigana (IE1 e IE2)

| # | Tentativa | Resultado | Motivo |
|---|---|---|---|
| 1 | Tirar os marcadores `%NF` e deixar as leituras | Trava ao criar jogo novo | O motor consome uma leitura por marcador; sobrando leituras, a abertura (92010200) se perde |
| 2 | Pôr os marcadores no fim da linha | Trava | `%NF` desenha sobre a letra seguinte, que não existe |
| 3 | Marcador seguido de espaços de 1 byte | Trava | Ele espera N letras de largura cheia (2 bytes) |
| 4 | Completar páginas vazias só com marcadores | Trava ao criar jogo novo | Uma página sem texto confunde o motor |
| 5 | Número de páginas `\f` diferente do japonês, mantendo o furigana | Trava | Os marcadores são contados por página |
| 6 | Deixar um `%NF` solto no texto traduzido | Trava em certos lugares | O marcador perde as letras que esperava |
| 7 | Carregar um save state feito com outra montagem | "Trava" sempre | Não é defeito da tradução: o save state guarda a memória da outra montagem |
| 8 | Corrigir todo número que coincida com o começo de um texto | Erro fatal na primeira fala | São números comuns (coordenadas, contadores), não posições |
| 9 | Fazer crescer uma linha que mantém o furigana | Erro fatal ao avançar | A rotina do ruby se perde com o texto maior |
| 10 | Deslocar uma linha com furigana porque outra cresceu | Texto vazio e congelamento | O mesmo da ❌#9 |
| 11 | Corrigir posições conforme o tipo do trecho apontado | Erro fatal depois de cerca de 20 minutos | Contadores coincidem por acaso com posições de texto |
| 12 | Tirar o furigana de todos os eventos, esvaziando leituras com outro tamanho | Tela preta ao criar jogo novo | Leituras e marcadores ficam desiguais |
| 13 | Crescer eventos com citações a etiquetas de 1 byte | Diálogo vazio | Essas etiquetas dividem o código com números comuns |

As de número 8, 10, 11 e 13 deixaram de importar quando se descobriu que as citações são **índices**: o código do
evento não deve ser alterado.

**Eventos muito sensíveis.** `92010100` a `92010509` (criar jogo) e `81000040` (tutorial, 473 marcadores) travaram
com várias das tentativas acima. A v3.2 e a montagem em português já os trazem traduzidos, com o formato correto
dos registros. Ao mexer neles, teste um jogo novo e a conversa inteira.

**NPC sem texto e controles presos** (área do clube, 92010510): sobravam leituras depois de tirar os marcadores.
A correção é eliminar as leituras das linhas traduzidas e só delas, para que marcadores e leituras continuem em
número igual.

## ❌ Emparelhar textos pela ordem das linhas

Alinhar o diálogo do DS com o do 3DS pela posição deixou **931 frases trocadas** por outras do mesmo evento: em 621
eventos o DS tem instruções a mais. O certo é usar o **número de cada texto** e alinhar o padrão de saltos
(`tools/audit_dialogo_ids.py`). Não usar `tools/ds_official.py` para gerar textos de novo.

## Limites de texto

| Lugar | Limite | Observação |
|---|---|---|
| Registro de texto (SSD ou `evet`) | 247 bytes mais o NUL | O tamanho é um byte e múltiplo de quatro |
| Linha de diálogo, janela de fábrica | 22 letras | O motor conta 12 pontos por letra: (240 + 32) / 12 |
| Linha de diálogo, janela ampliada | 37 letras | Exige mudar as duas larguras na CRO (abaixo) |
| Página de diálogo | 3 linhas | `%s` se expande antes da conta: deixe folga |
| Página no IE2 | 2 × letras + (linhas − 1) ≤ 131 bytes | Passar disso corta o texto e corrompe a pilha |
| Rótulo do lugar no minimapa | 10 casas, contando espaços | Com mais, a placa sai **vazia** |
| Aba do nome de quem fala (IE1) | 7 letras | Grupos de letras ajudam |
| Nome de item | 9 casas (18 bytes) | ❌ Letras de 1 byte não resolvem: o menu parte a linha depois de 10 letras |
| Título de time (`rpgtitle.STR`) | 9 letras | O campo tem 32 bytes, mas o jogo copia para um espaço de 18 |
| Nome de time na tela de pelada | 9 letras | |
| Objetivo (IE2) | 40 bytes | |
| Textos das CRO | O tamanho em bytes do japonês | O jogo copia para um espaço desse tamanho; sobra vira lixo na tela |

### ❌ Quebrar linhas pela largura real das letras (também ❌#15, no IE3)

Medir o desenho dá linhas que parecem caber, mas o motor conta 12 pontos fixos por letra e parte a palavra no meio.
Aplicar **as duas** contas: número de letras (onde o motor quebra) e largura do desenho (se sai da caixa).

### ❌ Alargar a caixa mudando um argumento do evento

O argumento 4 de `0x301c` escreve a largura, mas cada `0x301a` a escreve de novo antes da fala. Só mudar as
constantes na CRO funciona:

| Jogo | Arquivo | Quebra de linha (`0xF0`) | Desenho (`0x120`) |
|---|---|---|---|
| IE2 | `ina_main2.cro` | `0x66A24` e `0x4CABC` | `0x4D6A0` |
| IE3 | `ina_main3ogre.cro` | `0x04F3CC` e `0x039CEC` | `0x03A928` |

Mudar só a quebra, sem o desenho, continua mostrando a linha cortada.

## IE3

### ❌ #14: acrescentar páginas `\f`

De 79 715 linhas japonesas, só 22 têm `\f`. O motor desenha uma caixa por fala e o `\f` apenas volta ao começo, sem
limpar nem esperar o botão. O que vier depois se sobrepõe ou se perde. **Não acrescentar páginas.**

### ❌ #16: mudar o tamanho de um registro do `evet` sem refazer as citações

As falas seguintes perdem os primeiros bytes, exatamente na soma das diferenças anteriores (medido em três
capturas). O caminho certo é refazer todas as citações `@posição,tamanho` do evento, como em [`IE3.md`](IE3.md).

### ❌ #17: achar a citação por estatística

Procurar qual argumento "coincide com começos de registro" apontou `0x301a`, argumento 2, com 95 % de acerto, e era
falso: valores pequenos como 0 e 2 coincidem sempre. Antes de confiar numa correlação, pegar **um** evento e ver se
os valores têm a ordem de grandeza certa. Ao descartar uma hipótese, remover também o código que a usava.

### Nome de quem fala

A aba usa FONT8 com 8 pontos fixos por letra e um limite de 64, então a oitava letra pulava de linha ("Maserat" e
um "i" fora do lugar). A solução foi uma guarda na CRO, só para esse chamador, que respeita o espaço de 15 letras.

## Textos dentro das CRO

- Antes de trocar um texto, procurar citações **para dentro** dele, e não só para o começo. A opção "montanha" do
  IE1 usava os últimos bytes do nome de uma escola.
- Nunca deixar um texto vazio: o jogo desenha lixo. Usar um espaço de largura cheia.
- Listas lidas em sequência (`strlen + 1`) exigem que o bloco inteiro mantenha o tamanho. Os bytes podem ser
  redistribuídos entre os itens se nada aponta para dentro do bloco.
- Se um número vem depois do texto, ele tem posição fixa: não passar do número de letras do japonês.
- Verificar qual fonte aquela tela usa. Números romanos existem na BCFNT, mas não na NFTR, e saem em branco.

## Motores de texto e espaço entre letras

O jogo não tem um motor de texto só: diálogo, menus, blog, fichas e partida passam por rotinas diferentes, e o que
funciona numa tela pode não valer em outra. A lista completa, com endereços, está nos motores de texto do
[`HISTORICO.md`](HISTORICO.md).

- **Letras separadas demais num menu** quase nunca são culpa da fonte. A rotina recebe uma largura **forçada** (no
  gerenciador de texto, `+0x28`; nos menus, valores do ITX) e usa passo fixo. Com zero, vale a largura da própria fonte.
- ❌ Zerar `ArticleCharSpace` e parecidos no `.itx`: sem efeito, porque o valor vem da tabela compilada no `code.bin`. É
  preciso mudar a leitura na CRO.
- No gerenciador de texto, `+0x14` é o espaço extra entre letras e `+0x18`, o espaço entre linhas. ❌ Mudar esses valores
  sem os devolver: eles vazam para as telas seguintes, inclusive o diálogo.
- **No IE2, um só código de kanji na frase** (byte inicial a partir de `0x88`, como os grupos de letras) força passo fixo
  na frase inteira.
- ❌ Tratar o tamanho da cópia intermediária como se fosse o da tela: o blog do IE1 cortava o texto por causa de um espaço
  de 128 bytes na pilha, e não da caixa.
- `blogpost.dat`: registros de 584 bytes, e os dois últimos são o número do comentário. ❌ Usá-los para texto esvazia os
  comentários.
- `games.dat` cita `games.STR` por índice × 32 em `+0x2E`. O texto pode ser acrescentado no fim do arquivo.

## Código e textos das CRO: o que se aprendeu depois

- ❌ **"Sem referência" não quer dizer "sem uso".** O compilador também carrega textos com instruções condicionais
  (`addeq`, `ldrne`) e listas de passo fixo, em que só o primeiro item é citado.
- ❌ **Zeros não são espaço livre** se há relocação para aquele trecho. O único espaço demonstrável é o resto da última
  página do segmento de código, depois do tamanho declarado: em `ina_main3ogre.cro`, `0x29BF00` a `0x29BFFF`; em
  `ina_main2.cro` 1.4, `0x211A90` a `0x212000`. Essa é a exceção, descoberta depois, à regra de "não há espaço livre".
- O destino de uma relocação tem de cair dentro do tamanho declarado do segmento; senão o Azahar recusa o módulo. Mudar
  o valor de uma relocação existente é seguro.
- ❌ Trocar uma instrução por `bl` quando `lr` ainda está em uso: a rotina não volta.
- Executar a rotina num simulador de ARM (unicorn) acha erros que só ler o código não mostra. Escrever o CPSR antes de SP
  e LR.
- Um `%d` do texto europeu pode ser `%s` no japonês: conferir o que o código passa.

## Diagnósticos enganosos

- **Todas as estatísticas em 1** no capítulo da partida contra o Otaku é do próprio jogo: o evento 92051000 liga isso, e
  o 92051200 desliga.
- **Uma correção na CRO que "não fez efeito"** pode ser um save state com o programa antigo na memória. Abrir o jogo
  desde a tela de título.

## Grupos de letras

❌ Desenhar o grupo só em FONT12: a aba do nome mostrou os kanji originais, porque usa FONT8. Ver
[`TIPOGRAFIA.md`](TIPOGRAFIA.md).

- ❌ **Par de letras no nome que aparece na aba da fala do IE1.** O `unitbase.dat` do IE1 guarda o apelido duas vezes:
  em `+16` (placas da partida, aceita pares) e no fim do campo `+32`, que é o que a aba lê, com letras simples. Com
  pares ali, "Kabeyama" e "Kurimatsu" saíam amassados, já na primeira cena.
- Nos IE2 e IE3 a aba lê o mesmo nome curto das placas, com uma tabela de larguras por letra. Cada par também precisa
  da sua largura ali; sem ela, o espaço entre as letras sai irregular.
- ❌ **Decidir "ainda está em japonês" pelo código da letra.** Os pares ocupam códigos de kanji, então um nome já
  traduzido parece japonês. Foi assim que quase 900 nomes das listas de Extras do IE3 ficaram para trás. Comparar com
  o nome original do jogador, pelo número dele.

- O menu da coletânea (`ina_menu.cro`) usa a FONT12 sem compensar o recuo de cada letra: "i", "l" e "!" saem por cima
  da letra anterior. Lá os textos são UTF-8 num trecho de tamanho fixo.

- O nome do lugar no mapa fica gravado no salvamento com os códigos das tiras. Se `lugar_pt.py` mudar a ordem dos
  códigos, quem já tem um salvamento vê o nome embaralhado até trocar de área. A 0.3.0 mantém os códigos da 0.2.1.

## Imagens

- Procurar texto também nas ilustrações da história (`demo_bg`, `demobg`), nas fotos do museu, nos minimapas e nos
  `.lzs`. Comparar com a v3.2: arquivo que ela mudou e que continua igual ao dela é suspeito de estar em espanhol.

- Respeitar o retângulo QNA de cada peça (`tools/qna_regions.py`), e não a célula do atlas.
- Não mudar coordenadas, tamanho nem metadados do CTPK.
- Comprimir de verdade com SSZL (`tools/sszl.py`). Embrulhar sem comprimir deixou um fundo seis vezes maior, e o
  jogo não o carregou.
- Procurar cópias da mesma textura em outros `.arc`.
- Ignorar pontos transparentes ao medir a cor dominante.

## Vídeos

Resumo aqui, detalhes em [`MIDIA.md`](MIDIA.md): o 3DS não mostra os `.dat` de legenda; a orientação tem de ser
`0x16`; a versão x64 do mobipeg falha com vídeo complexo no Windows.

- ❌ **Vídeo com resolução maior que a original** (640x480 ou 512x384): tela preta e jogo travado.
- ❌ **Letra com til ou cedilha que passa da faixa do seu estado no botão.** Nas texturas com um estado por faixa
  (20 linhas por estado no título do IE1), o que passa é cortado e aparece como risco no estado vizinho.

## Travamentos que só aparecem no 3DS

O Azahar tolera a leitura do endereço 0 e segue em frente; o console para com "data abort". Depois de abrir uma
tela, procurar `unmapped` no registro do emulador: qualquer linha dessas é um travamento no 3DS.

- ❌ **Regravar a altura das letras junto com o número da fonte.** A rotina da v3.2 que centraliza o nome completo no
  IE1 (`ina_main1.cro`, 0x198d40) reescrevia o campo que guarda as duas coisas. No console a fonte chegava como -1 e
  o jogo travava em Elenco e Itens. O valor errado foi visto no relatório do Luma, mas a origem exata não foi
  reproduzida no emulador. Hoje a rotina não toca no campo (0x198e74), e o `code.ips` troca qualquer fonte fora de
  0 a 3 pela 0. As duas proteções juntas foram confirmadas no console.
- ❌ **Alargar a textura dos textos sem aumentar a memória reservada.** A largura sobe para a potência de 2 seguinte:
  de 128 para 152 pontos, cada texto passa a gastar 256, o dobro. Em "Recordes" do IE3 faltavam 24 KB dos 48
  reservados. `monta_cro.py` reserva 96.
- ❌ **Preencher com zeros até um campo maior que o do nome.** No `item.dat` do IE2 o nome vai até o byte 20 e o 21 é a
  categoria. Apagada, o jogo não reconhece mais os uniformes. Os montadores agora param se o campo invadir dados.

## Como investigar um travamento novo

1. Ligar o registro imediato do Azahar: `instant_debug_log=true` em
   `%APPDATA%\Azahar\config\qt-config.ini`. Sem isso o registro fica vazio quando o jogo fecha.
2. Anotar o PC do erro. `python tools/harvest_log.py` agrupa os erros por PC.
3. Localizar o evento (`DEBUG_IDS` ou busca do texto) e comparar com o original byte a byte.
4. Reduzir pela metade até achar o registro culpado.
5. Testar sempre com um **jogo novo**, nunca com save state de outra montagem.
