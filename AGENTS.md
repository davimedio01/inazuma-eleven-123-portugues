# Retomada do projeto

Leia primeiro [`CLAUDE.md`](CLAUDE.md). Para montar, instalar ou publicar, siga
[`docs/GUIA_DEPLOY.md`](docs/GUIA_DEPLOY.md).

## BLOQUEIO DE CAIXA E TIPOGRAFIA: ordem explícita do usuário

- O usuário do projeto original confirmou que a aparência dos diálogos da v20 está muito boa. É a referência
  aprovada. Não modificar caixa, dimensões, posição, tamanho da letra, glifos, espaçamento, fontes, codificação
  nem algoritmo de quebra de linha.
- Manter largura cheia, avanço de cálculo 11, limite 220 e três linhas por página, com as cinco fontes exatas
  verificadas por `tools/dialogue_lock.py`.
- As traduções novas se adaptam a essa configuração. Um texto longo não autoriza mudar a caixa, as fontes ou o
  motor para fazê-lo caber.
- Não eliminar, desativar, atualizar hashes nem contornar o bloqueio para compilar. Só um novo pedido explícito
  do usuário sobre a tipografia permite rever esta proteção. Um pedido geral de continuar ou traduzir não basta.
- 2026-12-24: o usuário do fork PT-BR autorizou acrescentar as letras do português. Isso é feito em
  `ie123kit.nucleo.fuentes.glifos_pt` (ver [`docs/TIPOGRAFIA.md`](docs/TIPOGRAFIA.md)), sem tocar nos arquivos
  congelados nem na caixa, no espaçamento ou nas quebras.
- Essa aprovação trata da aparência observada; não significa que toda a ROM ou todos os capítulos tenham
  passado pelo roteiro de teste.

### Atualização de 2026-11-10 (ordem explícita do usuário do projeto original): o que vale hoje no diálogo

- Em 2026-09-23 ele comparou com o original europeu no 3DS dele e autorizou, para o diálogo do IE1 e do IE3: (a) os
  avanços europeus em `FONT12.bcfnt`; (b) as quebras de linha e de caixa da versão europeia, uma a uma; (c) a janela
  larga na CRO (0x280, grade 0x2A0). As versões v3.0 em diante, e portanto a v3.2 que serve de base aqui, já são assim.
- Em 2026-11-10 ele confirmou que a autorização continua valendo. Portanto, **a referência do diálogo é o original
  europeu (3DS no IE1 e no IE3, DS espanhol no IE2), e não "avanço 11 / limite 220"**. Esses valores e os hashes de
  `tools/dialogue_lock.py` descrevem só o montador antigo (`tools/build_ie1_probe.py`) e continuam congelados: **não
  reconstruir o archive com esse montador nem aplicar a v20 sobre o texto europeu**.
- Continuam valendo a Norma 3 (não condensar), a Norma 4 ([`docs/LICOES.md`](docs/LICOES.md)), o
  [`docs/PROTOCOLO_DE_TESTE.md`](docs/PROTOCOLO_DE_TESTE.md) e a proibição de mexer em fontes, caixa ou codificação sem
  um novo pedido explícito do usuário.
- **Pedido explícito de 2026-11-11:** ele autorizou "uma letra por byte" SÓ nas descrições de menu do IE1
  (`command.STR`, `item.STR`, `unitbase.STR`). Não vale para o diálogo, as fontes nem a caixa. Fazer por lotes: um
  lote piloto pequeno que o usuário testa no jogo e, só se passar, o resto. Com cópia de segurança e revisão.

## Decisões do usuário deste fork

- Tradução direta do espanhol da v3.2 para português do Brasil.
- Golpes em japonês com letras latinas; nomes da versão japonesa; dublagem japonesa.
- Imagens e vídeos também em português. Alvo principal: 3DS real; o emulador serve para testar.
- Ferramentas podem ser baixadas, desde que fiquem dentro da pasta do projeto.

## Como trabalhar

- Ler `CLAUDE.md` e [`docs/PROTOCOLO_DE_TESTE.md`](docs/PROTOCOLO_DE_TESTE.md). O protocolo é instrução
  explícita: caixas de diálogo sem defeitos gráficos; percurso até a primeira pelada com vários NPCs; parar em
  cada falha, corrigir e repetir exatamente a reprodução antes de continuar.
- Ler [`docs/SCRIPT_DE_EVENTO.md`](docs/SCRIPT_DE_EVENTO.md) antes de mexer no texto. O reinsersor antigo omite
  o tamanho de cada registro. As conclusões antigas de impossibilidade não provam que o formato correto falhe.
- Quando o usuário estiver jogando e testando, o agente observa o emulador e os registros sem enviar teclas nem
  mouse, prepara as correções e volta ao ponto da falha com ele. O agente só joga por conta própria quando o
  usuário pedir.
- Não subir ROMs, extrações, registros nem dados oficiais recuperados. Guardar os originais e distinguir uma
  montagem candidata de uma versão verificada no jogo.

## Espaço em disco: instrução do usuário

- Não acumular montagens nem cópias antigas em `work/`. Manter só a candidata atual e as entradas de que ela
  precisa. Depois de verificar a candidata nova e a cópia instalada, apagar os binários da anterior, em vez de
  arquivá-los em outra pasta.
- Não gerar uma ROM completa a mais se basta atualizar o mod do Azahar.
- Eliminar intermediários de extração e empacotamento, caches que se regeneram e registros duplicados. Guardar
  os relatórios pequenos que ajudam no diagnóstico.
- Nunca apagar originais, jogos salvos, traduções revisadas, manifestos, recursos únicos ou ferramentas
  necessárias para refazer a candidata.
- Antes de apagar, conferir os caminhos absolutos, as dependências e a candidata instalada. Se o usuário limpou
  arquivos à mão, levantar o estado real e não supor que ainda existam montagens citadas em notas antigas.

## Ferramentas (ie123kit)

- O código Python vive em `tools/src/ie123kit` (instalar com `pip install -e tools[dev]`). Em `tools/` há só
  atalhos gerados com `python -m ie123kit.nucleo.compat.shims generar`. Mapa em
  [`tools/README.md`](tools/README.md).
- Os 5 congelados (`dialogue_typography.py`, `font_patch.py`, `dialogue_lock.py`, `build_ie1_probe.py`,
  `build_ui_revision.py`) continuam em `tools/` e não se tocam nem se copiam.
- Testes: `python -X utf8 -m pytest tools/tests -m "not requiere_rom"` (e `-m requiere_rom` no computador local,
  com `work/`). Guardas: `python -m ie123kit.nucleo.compat.guardia bloqueados`, `... guardia git` e
  `python -m ie123kit.nucleo.compat.shims comprobar`.
- Não se desativa nem se pula a CI `.github/workflows/toolkit.yml` (filtrada a `tools/**`) nem
  `.github/workflows/guardia.yml`, que roda **sem filtro de pastas** em todos os commits e é a que impede subir
  ROMs ou dados extraídos em qualquer pasta. Não acrescentar `paths` a `guardia.yml`.
