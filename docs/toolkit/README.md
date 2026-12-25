# Pacote ie123kit: plano e situação

O projeto em espanhol começou a passar os scripts soltos de `tools/` para um pacote, o `ie123kit`. A passagem foi
**pausada em 2026-09-16**, por decisão do dono daquele projeto. Este resumo substitui a especificação de 640 linhas e
os dois arquivos JSON de projeto, que continuam no [`HISTORICO.md`](../HISTORICO.md).

## Feito

| Etapa | Conteúdo |
|---|---|
| F1.0 | Linha de base e proteção dos bytes congelados |
| F1.1 | Esqueleto do pacote e regras de arquitetura |
| F1.2 | 27 scripts aposentados movidos para `tools/_archivo` |
| F1.3 | Código comum movido para `nucleo`, com atalhos nos nomes antigos |
| F1.4 | Divisão por jogo e fachadas em `_legado` |
| F1.5 | Testes, CI e fechamento da fase 1 |
| F2.1 | Serviço sem interface e tipos |
| F2.2 | Primitivas comuns e linha de comando mínima (`construir`, `parche`, `doctor`) |

## Não feito

- F2.3: pacotes completos por jogo. Há trabalho pela metade no branch `toolkit-f2.3-wip` do projeto original, sem
  revisão.
- F2.4: comando `ie123` com todos os verbos e retirada dos atalhos.
- F2.5: preparação para uma interface gráfica.

**Este fork não pretende terminar essa passagem.** A montagem em português usa os leitores de formato do pacote e os
seus próprios programas ([`release/ptbr/`](../../release/ptbr/)).

## Decisões que continuam valendo

- Os 5 arquivos congelados não saem de `tools/` nem são copiados.
- As regras de importação estão em [`ARQUITETURA.md`](../ARQUITETURA.md) e são testadas.
- As operações do serviço não lançam exceções: devolvem um `Resultado` com as incidências.
- Uma candidata é sempre da coletânea inteira, porque os três jogos dividem o mesmo `archive.fa`.
- Nunca se sobrescreve uma candidata existente.
- `probe_ie1_v66` e `v67` são as candidatas de referência dos testes `requiere_rom`. Não existem neste computador.
