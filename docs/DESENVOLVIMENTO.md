# Desenvolvimento

Para quem vai mexer no código. Para só montar e publicar a tradução, use o [`GUIA_DEPLOY.md`](GUIA_DEPLOY.md).

Antes de começar, leia a Norma 2 do [`CLAUDE.md`](../CLAUDE.md) (nunca subir ROMs nem conteúdo extraído) e as
[lições do que não funciona](LICOES.md).

## Preparar

```powershell
git clone https://github.com/davimedio01/inazuma-eleven-123-portugues.git
```

```powershell
python -m venv work/shared/herramientas/venv_testes
```

```powershell
work/shared/herramientas/venv_testes/Scripts/python -m pip install -e "tools[dev]"
```

O pacote `ie123kit` pede Python 3.12. O instalador público (`release/ptbr/instalar.py` e `videos.py`) só usa a
biblioteca padrão e funciona a partir do 3.10. As imagens em 4x (`imagens.py`) são opcionais e baixam numpy e opencv.

## O que está no repositório e o que você precisa ter

| No GitHub | Só no seu computador |
|---|---|
| `tools/`: pacote `ie123kit`, atalhos e testes | `Roms/`: as suas cópias |
| `release/ptbr/`: instalador, geradores do pacote, ferramentas de montagem | `work/`: jogo extraído, textos, imagens e vídeos em português, montagens |
| `translation/`: glossários e material herdado do espanhol | `logs/`: registros do emulador |
| `docs/` | `tools/bin/`: programas de terceiros |

## Partes do código

1. **`release/ptbr/`**: o que os usuários recebem. `instalar.py` aplica as diferenças; `videos.py` monta os vídeos;
   `imagens.py` amplia as imagens para o Azahar, se o usuário quiser; `gera_pacote.py`, `gera_videos.py` e
   `gera_imagens.py` criam os dados do pacote.
2. **`release/ptbr/ferramentas/`**: programas que montam a tradução. Eles rodam a partir de
   `work/shared/levantamento/`, onde estão os textos; no repositório fica a cópia versionada, sem os dados. Ao mudar
   um deles em `work/`, atualize a cópia.
3. **`tools/src/ie123kit/`**: o pacote herdado do projeto em espanhol, com os leitores e compressores de cada
   formato. Ver [`tools/README.md`](../tools/README.md) e [`ARQUITETURA.md`](ARQUITETURA.md).

## Testes

```powershell
python -X utf8 -m pytest tools/tests -m "not requiere_rom" -q
```

```powershell
python -X utf8 -m ruff check tools
```

```powershell
python -X utf8 -m ie123kit.nucleo.compat.guardia todo
```

```powershell
python -X utf8 -m ie123kit.nucleo.compat.shims comprobar
```

Os testes marcados `requiere_rom` precisam das montagens `probe_ie1_v66` e `v67` do projeto em espanhol, que este
fork não tem. A CI roda os demais no Windows e no Ubuntu.

## Receber correções do projeto original

```powershell
git remote add original https://github.com/luishidalgoa/inazuma-eleven-123-spanish.git
```

```powershell
git fetch original
```

O código de `tools/` ficou em espanhol para essa junção dar poucos conflitos. Na documentação haverá conflito, porque
aqui ela foi reescrita em português: mantenha a daqui e traga o que for novo. Uma versão nova da tradução em espanhol
muda a base do pacote; nesse caso, os hashes e a montagem precisam ser refeitos.

## Regras para o código

- Não tocar nos 5 arquivos congelados de `tools/` ([`AGENTS.md`](../AGENTS.md)).
- Não duplicar um leitor de formato que já existe no `ie123kit`.
- Verificar antes de gravar: conferir hashes de entrada e de saída e parar com erro quando algo não bate.
- Gravar num arquivo novo e só então substituir. Nunca alterar os originais extraídos.
- Formato novo descoberto vai para [`FORMATOS.md`](FORMATOS.md); caminho que falhou, para [`LICOES.md`](LICOES.md).

## Cadeia antiga em espanhol

As montagens v1 a v27 do projeto original usavam `reinsert.py`, `reinsert_var.py` e `build_3ds_var.py` com variáveis
como `SKIP_CRO` e `NO_CODE_PATCH`. Essa cadeia está aposentada. O registro está em
[`HISTORICO.md`](HISTORICO.md), e os motivos, em [`tools/_archivo/README.md`](../tools/_archivo/README.md).
