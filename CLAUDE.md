# Guia para o Claude (e colaboradores): Inazuma Eleven 1·2·3 em português

> **CAIXA DE DIÁLOGO BLOQUEADA a pedido explícito do usuário do projeto original:** a v20 é a referência
> visual aprovada. Cumprir o bloqueio de [`AGENTS.md`](AGENTS.md) e de `tools/dialogue_lock.py`. Não mudar
> caixa, fontes, codificação, espaçamento ou quebras de linha, nem desativar as verificações, ao continuar a
> tradução. Isso exige um novo pedido explícito do usuário sobre a tipografia, e não um pedido geral de
> continuar. Única exceção já autorizada (2026-12-24): acrescentar as letras do português, descrita em
> [`docs/TIPOGRAFIA.md`](docs/TIPOGRAFIA.md).

> **Atualização de 2026-11-10 (ordem do usuário do projeto original):** o diálogo do IE1 e do IE3 segue hoje os
> avanços, as quebras e a janela do original europeu, e não mais o "avanço 11 / limite 220" da v20. Não reconstruir
> com o montador antigo. Detalhes no [`AGENTS.md`](AGENTS.md).

O Claude Code lê este arquivo no início de cada sessão. Ele resume as **normas de trabalho**. Leia antes de agir.

## Norma 1: o trabalho fica registrado

**Cada tarefa pendente ou nova é registrada.** Nada fica só no chat.

- Este fork está com os issues do GitHub desativados. Enquanto for assim, o registro é
  [`docs/PENDENCIAS.md`](docs/PENDENCIAS.md). Se os issues forem ativados, criar um para cada item, com
  `gh issue create`, e fechar com `gh issue close` ou `Closes #N`.
- Antes de começar algo, ver se já existe registro; se não, criar.
- Ao começar, anotar que está em andamento. Ao terminar, marcar como concluído.
- Se surgir trabalho derivado (um erro, um formato novo, uma melhoria), registrar na hora.

## Norma 2: direitos autorais, nunca subir ROMs nem conteúdo extraído

- **Jamais** subir ROMs (`.3ds`, `.nds`, `.cia`…) nem conteúdo extraído delas (RomFS, `.STR`, `.dat`, `.arc`,
  diálogos ou descrições completos, fontes, gráficos, vídeos).
- O `.gitignore` bloqueia `roms/` e `work/`. Não desativar.
- Distribuem-se **só as diferenças** da tradução, as ferramentas e os glossários de termos curtos. Ver
  [`LEGAL.md`](LEGAL.md).
- Os vídeos em português não são publicados prontos: o pacote leva as legendas e os letreiros, e o instalador
  monta os vídeos com a cópia de quem instala.
- Antes de cada push, conferir com `git ls-files` que não entrou nada sensível.

## Norma 3: estilo e decisões do projeto

- **Português do Brasil**, traduzido direto do espanhol da v3.2.
- **Nomes de personagens e times na versão japonesa** (Endou Mamoru, Raimon, Teikoku).
- **Golpes em japonês com letras latinas.** Vozes japonesas.
- Termos já decididos: `translation/shared/glossary/ptbr_*.csv`.
- Commits pequenos e descritivos. Formatos em [`docs/FORMATOS.md`](docs/FORMATOS.md) e andamento em
  [`docs/ESTADO.md`](docs/ESTADO.md).
- Ferramentas em `tools/` (Python e PowerShell, sem interface gráfica). O código Python vive no pacote
  `tools/src/ie123kit`; em `tools/` ficam os atalhos com os nomes antigos e os 5 arquivos congelados do
  bloqueio v20. O código continua em espanhol, para facilitar a junção com o projeto original.
- **Os diálogos não são reescritos para caber.** Se uma frase não cabe na janela, ela é repartida em mais
  caixas ou páginas, ou a janela é ampliada, mas nunca se condensa nem se tiram palavras. Onde o jogo não
  permite outra página, seguir os limites de [`docs/LICOES.md`](docs/LICOES.md).

## Norma 4: não repetir erros já detectados

Antes de mexer na **reinserção de diálogos ou no furigana** (`tools/reinsert.py`, código real em
`ie123kit._legado.reinsert`), ler **[`docs/LICOES.md`](docs/LICOES.md)**. Ele lista cada caminho que JÁ foi
testado em emulador e FALHOU, com o motivo. Cada entrada custou uma montagem de cerca de 15 minutos e um teste
do usuário. **Não repetir o que está marcado com ❌.** Ao descobrir uma falha ou limitação nova, **acrescentar
ali** na hora.

## Norma 5: organização por jogo

Todo recurso fica na pasta do seu jogo (`ie1/`, `ie2/<versão>/`, `ie3/<versão>/`) ou em `shared/`, se for
comum à coletânea, tanto em `work/` como em `Roms/` e `translation/`. Nada novo na raiz de `work/`. Ver
**[`docs/ARQUITETURA.md`](docs/ARQUITETURA.md)**.

## Estado e documentação

- **Critério obrigatório para o IE1 (2026-09-05):** seguir
  **[`docs/PROTOCOLO_DE_TESTE.md`](docs/PROTOCOLO_DE_TESTE.md)**. Testar até a primeira pelada, falar com
  vários NPCs, parar na primeira falha, corrigir e repetir a reprodução antes de continuar. Não aceitar caixas
  de diálogo com defeito gráfico nem declarar estabilidade só com validação fora do jogo.
- **Montar, instalar e publicar: [`docs/GUIA_DEPLOY.md`](docs/GUIA_DEPLOY.md)**
- **⚠️ Lições (o que NÃO funciona): [`docs/LICOES.md`](docs/LICOES.md)**
- Situação: [`docs/ESTADO.md`](docs/ESTADO.md). Pendências: [`docs/PENDENCIAS.md`](docs/PENDENCIAS.md)
- Formatos (B123, ARCV, `.STR`, `.dat`, codificação): [`docs/FORMATOS.md`](docs/FORMATOS.md) e
  [`docs/SCRIPT_DE_EVENTO.md`](docs/SCRIPT_DE_EVENTO.md). Particularidades do IE3: [`docs/IE3.md`](docs/IE3.md)
- Vídeos e áudio: [`docs/MIDIA.md`](docs/MIDIA.md)
- Ferramentas: [`tools/README.md`](tools/README.md) e [`docs/toolkit/README.md`](docs/toolkit/README.md)
- Registros antigos em espanhol: [`docs/HISTORICO.md`](docs/HISTORICO.md)
- CI do toolkit (Windows e Ubuntu; não se desativa): [`.github/workflows/toolkit.yml`](.github/workflows/toolkit.yml)
- Guarda global contra ROMs (Norma 2) e bloqueio v20, em todos os commits e sem filtro de pastas:
  [`.github/workflows/guardia.yml`](.github/workflows/guardia.yml)
- Glossário: [`translation/shared/glossary/`](translation/shared/glossary/)
