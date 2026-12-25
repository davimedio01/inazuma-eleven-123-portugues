# Ferramentas

O código Python vive no pacote `ie123kit`, em `tools/src/ie123kit`. Ele vem do projeto em espanhol e continua em
espanhol, para facilitar a junção com o original. Este índice está em português.

Para montar e publicar a tradução em português, o caminho é outro: [`docs/GUIA_DEPLOY.md`](../docs/GUIA_DEPLOY.md) e
[`release/ptbr/`](../release/ptbr/). Esses programas usam os leitores de formato daqui.

> Norma 2: nunca se sobem ROMs nem dados extraídos (`Roms/` e `work/` são ignorados). A CI verifica.

## O que há em `tools/`

- 5 arquivos congelados do bloqueio v20;
- 31 atalhos sem lógica, com os nomes antigos;
- 6 scripts `.ps1`;
- `src/` (pacote), `tests/`, `_archivo/` (aposentados), `pyproject.toml` e `bin/` (local, ignorada pelo Git).

## Começar

- Instalar: `pip install -e tools[dev]`, com Python 3.12.
- Sem instalar também funciona: cada atalho acrescenta `src/` ao caminho. `python tools/fa_unpack.py …` e
  `import lz10` continuam valendo.
- Módulos novos rodam assim: `python -m ie123kit.<caminho.do.modulo>`.

### O comando `ie123`

Igual a `python -m ie123kit.cli`. Opções gerais: `--proyecto PASTA` e `--json`.

```
ie123 construir --base probe_ie1_v66 --capas work/ie1/capas/v67/titulo_logo --salida probe_ie1_v67
ie123 parche --rom-base "Roms/shared/....3ds" --rom-parcheada build/123.3ds --salida patch/x.xdelta
ie123 doctor
```

- `construir` monta uma candidata da coletânea inteira a partir de camadas do projeto em espanhol. Não sobrescreve e
  sempre executa o bloqueio v20.
- `construir` também sincroniza `usearch.dat` com `unitbase.dat` no fim ([`docs/ARQUITETURA.md`](../docs/ARQUITETURA.md)).
  `--sin-sincronia-usearch` serve só para reproduzir hashes antigos, como o da v67.
- `parche` gera um `.xdelta`.
- `doctor` confere o ambiente, sem internet e sem exigir ROM.

Códigos de saída: `0` certo, `1` problemas na validação, `2` uso errado, `3` violação do bloqueio tipográfico, `4`
falta um programa externo, `5` operação não suportada. Os demais verbos planejados nunca foram feitos
([`docs/toolkit/README.md`](../docs/toolkit/README.md)).

## Usos mais comuns

| Para | Comando |
|---|---|
| Abrir um `archive.fa` | `python tools/fa_unpack.py archive.fa -o work/pasta` |
| Extrair uma ROM de DS | `python tools/nds_unpack.py` |
| Ler ou regravar textos de evento | módulo `ie123kit.nucleo.eventos.ssd` |
| Comprimir e abrir SSZL ou LZ10 | módulos `ie123kit.nucleo.compresion.sszl` e `lz10` |
| Abrir um `.arc` | módulo `ie123kit.nucleo.contenedores.arcv` |
| Ler e trocar texturas CTPK | módulo `ie123kit.nucleo.graficos.ctpk` |
| Ver os retângulos de um QNA | `python tools/qna_regions.py` |
| Medir uma fonte NFTR | `python tools/nftr_metrics.py` |
| Desenhar as letras do português | `python -m ie123kit.nucleo.fuentes.glifos_pt` |
| Mudar o título no menu do 3DS | `python tools/patch_smdh_title.py` |
| Juntar os erros do Azahar | `python tools/harvest_log.py` |
| Conferir se `usearch.dat` corresponde a `unitbase.dat` | `python -X utf8 -m ie123kit.servicio.sincronia_usearch verificar <archive.fa>` |
| Limpar caches e temporários | `python tools/limpiar_work.py --auto` |
| Conferir o bloqueio v20 numa candidata | `python -m ie123kit.nucleo.validar.bloqueo --candidata <archive.fa>` |

O último compara com as fontes exatas da v20. A montagem em português acrescenta letras às fontes, então não passa
nele: ele serve às candidatas do projeto em espanhol.

### Scripts `.ps1`

| Script | O que faz | Precisa de |
|---|---|---|
| `extract_romfs.ps1` | Extrai ExeFS e RomFS de um `.3ds` descriptografado | `tools/bin/3dstool.exe` |
| `extract_nds.ps1` | Extrai uma ROM de DS | `tools/bin/ndstool.exe` |
| `build_patch.ps1` | Gera um `.xdelta` entre duas ROMs | `tools/bin/xdelta3.exe` |
| `jugar.ps1` | Abre uma montagem no Azahar e, ao fechar, junta os erros da sessão | Azahar instalado |
| `setup_mobipeg.ps1` | Baixa e confere o mobipeg v2.1 x86 | `gh` |
| `setup_vgmstream.ps1` | Baixa o leitor de áudio vgmstream | `gh` |

## Registro de erros do emulador

`harvest_log.py` lê o registro do Azahar, agrupa os erros pelo PC, separa os fechamentos do ruído do próprio emulador
e junta tudo em `logs/runtime_errors.json` e `logs/INFORME_ERRORES.md`. A pasta `logs/` é ignorada pelo Git.

## Testes

- Sem ROM, como na CI: `python -X utf8 -m pytest tools/tests -m "not requiere_rom" -q`.
- Com ROM e as candidatas do projeto em espanhol: `python -X utf8 -m pytest tools/tests -m requiere_rom -q`.

| Pasta de `tools/tests/` | Conteúdo |
|---|---|
| `unidad/` | testes por área (texto, gráficos, compressão, eventos) |
| `arquitectura/` | regras de importação ([`docs/ARQUITETURA.md`](../docs/ARQUITETURA.md)) |
| `compat/` | atalhos, nomes públicos e candidatas de referência |
| `contrato/` | serviço e linha de comando |
| `requiere_rom/` | precisa das candidatas v66 e v67 |

No Linux, 5 testes de `test_pintado.py` são pulados porque dependem da Arial. O mesmo código é testado lá com outra
fonte.

## CI e guardas

- [`guardia.yml`](../.github/workflows/guardia.yml) roda **em todos os commits, sem filtro de pastas**. Falha se o Git
  rastrear `Roms/`, `work/`, arquivos do jogo (`.3ds`, `.cia`, `.nds`, `.fa`, `.arc`, `.lzs`, `.STR`, `.dat`, `.pkb`,
  `.pkh`, `.bcfnt`, `.NFTR`, `.moflex`, `.mods`, `.SAD`) ou PNG de mais de 256 KB fora de `logos/`, ou se um
  congelado mudar. Não acrescentar `paths` a ele.
- [`toolkit.yml`](../.github/workflows/toolkit.yml) roda quando `tools/**` muda, no Windows e no Ubuntu: guardas,
  atalhos, ruff e testes.

A CI não se desativa nem se pula.

## Congelados (bloqueio v20)

`dialogue_typography.py`, `font_patch.py`, `dialogue_lock.py`, `build_ie1_probe.py` e `build_ui_revision.py` ficam em
`tools/`, intactos, com `-text` no `.gitattributes` e fora do ruff e do black. O pacote os carrega com
`ie123kit.nucleo.config.congelados.cargar`, sem copiar o código.

## Atalhos

- Cada `tools/<nome>.py` troca a sua entrada em `sys.modules` pelo módulo real. Não se editam à mão.
- `python -m ie123kit.nucleo.compat.shims generar <nome>` cria, `… listar` mostra e `… comprobar` verifica.
- **Fachadas:** módulos com linha de comando guardam o `main()` antigo em `ie123kit/_legado/`.
- **Quarentena:** `ds_roster`, `reinsert_var`, `ssd_reinsert` e `validate` só rodam com `--legado-lo-se`, porque
  fazem parte dos caminhos que falharam. `ds_official` exige o mesmo para `main` e `align`.

| Atalho em `tools/` | Módulo real | Lógica em | Tipo |
|---|---|---|---|
| `audit_dialogo_ids.py` | `ie123kit._legado.audit_dialogo_ids` | `nucleo.eventos.alineado_ids` | fachada |
| `bcfnt.py` | `ie123kit._legado.bcfnt` | `nucleo.fuentes.bcfnt` | fachada permanente (`font_patch.py` faz `from bcfnt import BCFNT`) |
| `blz.py` | `ie123kit._legado.blz` | `nucleo.compresion.blz` | fachada |
| `build_glossary.py` | `ie123kit._legado.build_glossary` | `nucleo.texto.nds_latin` | fachada |
| `ctpk_ui.py` | `ie123kit.nucleo.graficos.ctpk` | — | apelido direto |
| `ds_official.py` | `ie123kit._legado.ds_official` | `nucleo.texto.nds_latin` + `nucleo.eventos.alineado_ids` | fachada (`--legado-lo-se`) |
| `ds_roster.py` | `ie123kit._legado.ds_roster` | — | quarentena |
| `fa_repack.py` | `ie123kit._legado.fa_repack` | `nucleo.contenedores.fa` (`fe_offset_of`) | fachada |
| `fa_unpack.py` | `ie123kit._legado.fa_unpack` | `nucleo.contenedores.fa` | fachada |
| `harvest_log.py` | `ie123kit._legado.harvest_log` | `nucleo.construir.registro_azahar` | fachada |
| `ie1_keyboard.py` | `ie123kit.ie1.graficos.teclado` | — | apelido direto |
| `legacy_sprite.py` | `ie123kit.nucleo.graficos.pac_sprite` | — | apelido direto |
| `limpiar_work.py` | `ie123kit._legado.limpiar_work` | `nucleo.construir.limpieza` | fachada |
| `lz10.py` | `ie123kit.nucleo.compresion.lz10` | — | apelido direto sem linha de comando (autoteste: `python -m ie123kit.nucleo.compresion.lz10`) |
| `mods_to_moflex.py` | `ie123kit._legado.mods_to_moflex` | `nucleo.media.moflex` + `nucleo.media.subtitulos_dat` | fachada |
| `nds_unpack.py` | `ie123kit._legado.nds_unpack` | `nucleo.contenedores.nds_rom` | fachada |
| `nftr_metrics.py` | `ie123kit._legado.nftr_metrics` | `nucleo.fuentes.nftr` | fachada |
| `patch_smdh_title.py` | `ie123kit._legado.patch_smdh_title` | `nucleo.ejecutable.smdh` | fachada |
| `pkb_unpack.py` | `ie123kit._legado.pkb_unpack` | `nucleo.eventos.packnum` + `nucleo.texto.nds_latin` | fachada |
| `qna_regions.py` | `ie123kit.nucleo.graficos.qna` | — | apelido direto |
| `reinsert.py` | `ie123kit._legado.reinsert` | `nucleo.texto.sjis_portador` + `nucleo.texto.tipografia_v20` | fachada |
| `reinsert_var.py` | `ie123kit._legado.reinsert_var` | — | quarentena |
| `ssd_records.py` | `ie123kit.nucleo.eventos.ssd` | — | apelido direto |
| `ssd_reinsert.py` | `ie123kit._legado.ssd_reinsert` | — | quarentena |
| `sszl.py` | `ie123kit.nucleo.compresion.sszl` | — | apelido direto |
| `translate_ui_textures.py` | `ie123kit._legado.translate_ui_textures` | `nucleo.graficos.pintado` | fachada |
| `ui_archive.py` | `ie123kit._legado.ui_archive` | `nucleo.contenedores.arcv` + `nucleo.compresion.sszl` | fachada |
| `validate.py` | `ie123kit._legado.validate` | — | quarentena |
| `verify_candidate.py` | `ie123kit._legado.verify_candidate` | `nucleo.validar.candidata` + `ie1.verificar` | fachada |
| `dialogue_typography.py` | fica em `tools/` | reexportado em `nucleo.texto.ancho_completo` (+ `decode_fullwidth` novo) | congelado |
| `build_ie1_probe.py` | fica em `tools/` | reexportado em `nucleo.texto.tipografia_v20` | congelado |
| `font_patch.py` | fica em `tools/` | reexportado em `nucleo.fuentes.glifos` | congelado |
| `dialogue_lock.py` | fica em `tools/` | carregado com `nucleo.config.congelados.cargar` | congelado |
| `build_ui_revision.py` | fica em `tools/` | cópia em `nucleo.construir.candidata` (o original continua em uso) | congelado |

Os scripts aposentados estão em [`_archivo/`](_archivo/README.md), com o motivo e o substituto de cada um.

## Programas de terceiros

Não são incluídos no repositório. Coloque os executáveis em `tools/bin/` ou `work/shared/herramientas/`.

| Programa | Para quê | Fonte |
|---|---|---|
| 3dstool | Extrair e refazer NCSD, NCCH, ExeFS e RomFS | https://github.com/dnasdw/3dstool |
| ctrtool | Inspecionar e extrair CIA e NCCH | https://github.com/3DSGuy/Project_CTR |
| GodMode9 | Copiar e descriptografar no próprio console | https://github.com/d0k3/GodMode9 |
| mobipeg | Ler e gravar vídeos `.moflex` (usar a v2.1) | https://github.com/quatric/mobipeg |
| Pingouin | Abrir arquivos `.fa` da Level-5 | https://github.com/Tiniifan/Pingouin |
| Nyanko | Editor de texto da Level-5 | https://github.com/Tiniifan/Nyanko |
| ndstool | Extrair e refazer ROMs de DS | https://github.com/devkitPro/ndstool |
| Tinke | Explorar arquivos de DS | https://github.com/pleonex/tinke |
| xdelta3 | Gerar e aplicar `.xdelta` | https://github.com/jmacd/xdelta |
| vgmstream | Ouvir os áudios `.SAD` | https://github.com/vgmstream/vgmstream |
| Azahar | Emulador de 3DS | https://azahar-emu.org/ |
