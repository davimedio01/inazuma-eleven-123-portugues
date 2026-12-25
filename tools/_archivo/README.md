# tools/_archivo: scripts aposentados

Scripts retirados de `tools/` pelo projeto em espanhol na passagem para o pacote `ie123kit`.

- **Não são importáveis:** a pasta não tem `__init__.py` nem está no caminho do Python.
- Ficam **só como registro**. O mais provável é que não rodem: usam estruturas antigas de `work/`.
- Estão fora do ruff, do black e dos testes.

Antes de reaproveitar uma ideia daqui, leia [`docs/LICOES.md`](../../docs/LICOES.md). Os números de issue são do
[repositório original](https://github.com/luishidalgoa/inazuma-eleven-123-spanish/issues).

| Script | Motivo | Substituto |
|---|---|---|
| `pkb_scan.py` | Partia de uma ideia errada: texto dentro do código, sem LZ10 | `ie123kit.nucleo.eventos.packnum` |
| `reinsert_test.py` | Prova de conceito | `ie123kit.nucleo.texto.sjis_portador`, `_legado/reinsert.py` |
| `recompress_test.py` | Diagnóstico da v9, com caminhos que não existem mais | Nenhum |
| `build_translation.py` | **PERIGOSO: não reutilizar.** Sobrescreve `translation/ie*/dialogo.csv` emparelhando pela ordem | Emparelhar pelo id (`tools/audit_dialogo_ids.py`), issue 36 |
| `str_align.py` | Emparelhamento ingênuo por índice | `ie123kit.nucleo.texto.nds_latin` |
| `nds_str_dump.py` | Despejo simples da fase inicial | `nds_latin` e `tools/build_glossary.py` |
| `tr_prepare.py`, `tr_merge.py` | Fluxo de lotes já terminado, com caminhos quebrados | Nenhum |
| `align_events.py` | Alinhador pela ordem, falhou | Emparelhar pelo id |
| `audit_ie1_voiced_text.py` | Trocado pela auditoria por id | `ie1/media/voces.py` |
| `verify_build.py` | Verificações da época da v27 | `tools/verify_candidate.py` |
| `verify_v21.py` | Verificações da v21, que não existe mais | `tools/verify_candidate.py` |
| `fix_ie1_title_logo.py` | Refeito por camadas posteriores | Camada `v67/titulo_logo` do projeto original |
| `compact_typography.py` | Experimentos superados pelo bloqueio v20 | `tools/dialogue_lock.py` |
| `build_match_content_patch.py`, `build_mch_patch.py` | Geraram as partidas da v21 à v27 | Camadas `v33/mch_story` e `v55/pachangas` |
| `build_3ds.py` | Montador das versões v1 a v9 | `tools/build_ui_revision.py` e `tools/verify_candidate.py` |
| `build_3ds_var.py` | **PERIGOSO: não reutilizar.** Sem `SKIP_CRO` e `NO_CODE_PATCH`, aplica remendos que falharam | Idem |
| `build_fontui.py` | **PERIGOSO: não reutilizar.** Passa FONT12T por um editor incompatível | `tools/font_patch.py`, `tools/dialogue_lock.py` |
| `ui_insert.py` | **PERIGOSO: não reutilizar.** Escrevia nomes sem o NUL final | Issue 16 do projeto original |
| `probe_ie1_spacing.py` | Experimento da v18; as fontes contrariam o bloqueio v20 | Bloqueio v20 |
| `build_ie1_movies.py` | Trocado por uma camada | Camada `v58/cinematicas` |
| `reorganizar_proyecto.py` | Mudança de pastas de 2026-09-16, já feita | Nenhum |
| `tests/test_compact_typography.py` | Testa um módulo aposentado | Nenhum |
| `tests/test_validate_inputs.py` | Testa `validate.py`, em quarentena | `ie123kit/_legado/validate.py` |
| `ie1_tables.py` | Dividido | `ie123kit.nucleo.registros.tabla_fija`, `ie123kit.ie1.texto.tablas` |
| `ie1_media.py` | Dividido | `ie123kit.nucleo.media.audio`, `ie123kit.ie1.media.voces` |
| `validate_ie1_media.py` | Regras movidas | `ie123kit.ie1.verificar` |
| `patch_exefs.py` | Dependia de `patch_code.py` | `ie123kit.nucleo.contenedores.exefs` (experimental) |
| `patch_code.py` | **PERIGOSO: não reutilizar.** Saltos impossíveis para a CRO; o jogo fecha em `0xAD9E38` | Nenhum |
| `patch_cro.py` | **PERIGOSO: não reutilizar.** `0x50E14` é área de relocação; o jogo fecha em `0xAD9E1C` | Nenhum |
