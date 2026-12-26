# Guia de montagem, instalação e publicação

Para o usuário e para uma IA que trabalhe no repositório. Há três caminhos:

| Caminho | Quem usa | O que precisa |
|---|---|---|
| [1. Instalar](#1-instalar-uma-versão-publicada) | Quem só quer jogar | Cópia do jogo e o pacote publicado |
| [2. Montar](#2-montar-a-partir-dos-textos) | Quem mexe na tradução | A pasta `work/` completa, neste computador |
| [3. Publicar](#3-publicar-uma-versão-nova) | Quem mantém o projeto | O resultado do caminho 2 e acesso ao GitHub |

O repositório sozinho **não basta para montar**. Os diálogos, as imagens e os vídeos ficam só em `work/`, por
causa dos direitos autorais (Norma 2). Veja [o que guardar em backup](#o-que-guardar-em-backup).

## 1. Instalar uma versão publicada

### O que separar

- A sua cópia **japonesa** do jogo, em `.3ds` ou `.cia` **descriptografado**. Um arquivo tirado do próprio
  console com o GodMode9 pode ser descriptografado nele mesmo.
- A atualização 1.1 do jogo (o arquivo dela se chama 1.4.0), também descriptografada.
- A [tradução em espanhol v3.2](https://github.com/luishidalgoa/inazuma-eleven-123-spanish/releases/tag/v3.2).
- [Python 3.10 ou mais novo](https://www.python.org/downloads/). No Windows, marque "Add Python to PATH".
- Cerca de 6 GB livres no computador e 1,8 GB no cartão SD.

### Passo a passo

1. Abra o instalador da v3.2, informe o jogo e a atualização, escolha os nomes **"Occidentales"** e a opção
   **"Solo preparar"**. Ele cria a pasta `Inazuma123-es-3.2`. Os nomes japoneses entram no passo 3.
2. Baixe o pacote em português em
   [Releases](https://github.com/davimedio01/inazuma-eleven-123-portugues/releases) e descompacte tudo.
3. Abra `Instalar.bat` e informe a pasta da v3.2, o arquivo japonês do jogo e uma pasta nova para o resultado.
   Pelo terminal, dentro da pasta do pacote:

   ```powershell
   python instalar.py "C:\caminho\Inazuma123-es-3.2" "C:\caminho\portugues" --jogo "C:\caminho\jogo.3ds"
   ```

4. Espere. Os textos levam poucos minutos. Os 130 vídeos com texto são regravados no seu computador, e isso leva
   de 20 minutos (processador com 16 núcleos) a mais de uma hora. Se parar no meio, rode de novo com a mesma
   pasta: os vídeos prontos são aproveitados.

### No 3DS

1. Use Luma3DS 13.1 ou mais novo. O jogo e a atualização 1.1 precisam estar instalados.
2. Se o cartão já tiver `luma/titles/00040000000BB800`, renomeie essa pasta, para poder voltar atrás.
3. Copie a pasta `luma` do resultado para a raiz do cartão SD.
4. Ligue o console segurando SELECT, marque **Enable game patching** e salve com START.

### No Azahar

1. Instale o jogo e a atualização 1.1.
2. Clique com o botão direito no jogo, abra a pasta de mods e copie para lá a pasta `romfs` e o arquivo `code.ips` que estão em
   `luma/titles/00040000000BB800`. O caminho final fica
   `%APPDATA%\Azahar\load\mods\00040000000BB800\romfs`.

Para desinstalar, apague a pasta `00040000000BB800`. O jogo instalado não muda.

### Opções do instalador

| Opção | Efeito |
|---|---|
| `--jogo ARQUIVO` | Cópia japonesa: `.3ds`, `.cia`, `.cxi` ou uma pasta com o `archive.fa` original |
| `--sem-videos` | Não monta os vídeos. É rápido e dispensa o arquivo do jogo, mas as legendas ficam em espanhol |
| `--conversor PASTA` | Usa um mobipeg v2.1 já baixado, para quem está sem internet ou fora do Windows |
| `--paralelos N` | Quantos vídeos gravar ao mesmo tempo. Diminua se o computador ficar lento |
| `--imagens-4x` | Gera também as imagens em 4x, só para o Azahar |
| `--ampliador PASTA` | Usa um Real-ESRGAN (ncnn-vulkan) já baixado |

### Imagens em 4x no Azahar (opcional)

O instalador pergunta se você quer gerar as imagens em 4x. Elas são ampliadas no seu computador com o
[Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN), a partir da tradução instalada: o pacote leva só a lista de
onde elas estão. É preciso uma placa de vídeo com Vulkan e 5 GB livres. O 3DS não usa essas imagens.

1. Responda "s" à pergunta, ou abra depois `Imagens 4x para o Azahar.bat` e informe a pasta já instalada. Se parar
   no meio, abra de novo esse arquivo: as imagens prontas são aproveitadas.
2. Copie a pasta `load`, de dentro de `imagens-4x-azahar`, para a pasta de usuário do Azahar.
3. Nas configurações de gráficos, ligue as texturas personalizadas (Use Custom Textures).

### Problemas comuns

| Mensagem ou sintoma | O que fazer |
|---|---|
| "O arquivo do jogo está criptografado" | Use a cópia descriptografada, a mesma que a v3.2 aceita |
| "não é o esperado. É preciso a tradução em espanhol v3.2" | A pasta não é da v3.2 de 13/12/2026, foi feita sem a atualização ou com os nomes japoneses. Refaça o passo 1 |
| "não é a versão esperada (japonesa 1.0, sem tradução)" | O arquivo do jogo já foi modificado ou é de outra versão |
| "Não consegui baixar o conversor" | Baixe `mobipeg-windows-x86.zip` da [v2.1](https://github.com/quatric/mobipeg/releases/tag/v2.1) e use `--conversor` |
| "não ficou como deveria. O conversor precisa ser o mobipeg v2.1" | Outra versão do mobipeg grava bytes diferentes. Use exatamente a v2.1 (x86 no Windows) |
| O jogo abre em japonês | "Enable game patching" está desligado ou a pasta foi para o lugar errado |
| O 3DS trava ao abrir Elenco ou Itens no jogo 1, ou Recordes no jogo 3 | Versão 0.3.0 ou anterior. Copie de novo a pasta `luma` inteira da 0.3.1, inclusive o `code.ips` |
| No jogo 2, a lista de uniformes aparece vazia | Versão 0.3.0 ou anterior. Copie de novo a pasta `luma` da 0.3.1 |
| O nome do lugar aparece embaralhado | O jogo salvo veio de outra versão. Mude de área |
| O jogo trava num save state do emulador | Save states guardam a memória da versão antiga. Use o salvamento do próprio jogo |

## 2. Montar a partir dos textos

Todos os comandos rodam na raiz do repositório.

### O que precisa existir em `work/`

| Pasta | Conteúdo | Como refazer |
|---|---|---|
| `work/shared/base_3ds/romfs` | Jogo japonês 1.0 extraído | `ctrtool` sobre a sua cópia (abaixo) |
| `work/shared/base_3ds_update/romfs` | Atualização 1.4.0 extraída | `ctrtool` sobre a atualização |
| `work/shared/release_v32/es` | `archive.fa` e `cro/` da v3.2 com nomes "Occidentales" | Instalador da v3.2 com "Solo preparar"; copie o conteúdo da `romfs` |
| `work/shared/release_v32/romaji` | O mesmo, com os nomes japoneses | Instalador da v3.2 com os nomes "Originales" |
| `work/shared/levantamento` | **Textos, imagens e vídeos em português** e os programas de montagem | **Não dá para refazer.** Só existe aqui e no backup |
| `work/shared/herramientas` | mobipeg, gh, ambiente de testes | Baixar de novo |
| `work/shared/py_libs` | Pillow, numpy e OpenCV | `pip install --target work/shared/py_libs pillow numpy opencv-python-headless` |

Extração (o `ctrtool` é do [Project_CTR](https://github.com/3DSGuy/Project_CTR)):

```powershell
ctrtool -n 0 --exefsdir=work/shared/base_3ds/exefs --romfsdir=work/shared/base_3ds/romfs --exheader=work/shared/base_3ds/exheader.bin "jogo.cia"
```

Os vídeos também precisam do `ffmpeg` comum no PATH, com os filtros `ass` e `drawbox`.

### Onde editar

Dentro de `work/shared/levantamento/`:

| Arquivo | O que tem |
|---|---|
| `leg/dlg/pNNNNN.txt` | Diálogos em lotes. Cada bloco começa com `#número`, e o número é a posição em `leg/dlg/src.json` |
| `leg/dlg/termos.json` | Nomes e golpes trocados automaticamente nos diálogos |
| `leg/*_pt.txt`, `leg/*_pt1.txt`, `leg/golpes*.json`, `leg/itens*.json` | Itens, golpes, jogadores, lugares, objetivos, menus |
| `leg/ui_pt.txt`, `leg/ajuda*.txt` | Textos desenhados em imagens |
| `leg/pt.json` | Legendas dos vídeos: `{vídeo: [[início, fim, texto], ...]}`, com tempos em 1/30 de segundo |
| `img/*.pkl` | Imagens prontas, geradas pelos programas `img_*.py` |
| `video/pt/` | Vídeos em português prontos |

Ver um lote de diálogos e conferir a edição:

```powershell
$env:PYTHONIOENCODING = "utf-8"
$env:PYTHONPATH = "tools/src;tools;work/shared/levantamento;work/shared/levantamento/rev;work/shared/py_libs"
```

```powershell
python work/shared/levantamento/dlg.py ver 1200 40
```

```powershell
python work/shared/levantamento/dlg.py junta
```

As regras de tamanho estão em [`LICOES.md`](LICOES.md). A montagem para com erro quando um texto não cabe ou
falta: não desative a verificação, ajuste o texto.

### Montar

1. Se mudou imagem de menu: `python work/shared/levantamento/img_junta.py ui`. Para os créditos e a tela da abertura,
   troque `ui` por `creditos`.
2. Se mudou legenda de vídeo: apague a linha dele em `video/pt_log.jsonl` e rode
   `python work/shared/levantamento/todos.py`, que grava os que faltam.
3. Montagem completa, cerca de 10 minutos, no Git Bash:

   ```
   bash work/shared/levantamento/tudo.sh
   ```

   O resultado fica em `work/shared/teste_pt/romfs/` (`archive.fa` e `cro/`), junto com uma cópia de teste para o
   emulador. Se só mudou texto de programa (CRO), `python work/shared/levantamento/so_cro.py` é mais rápido.
4. Teste no emulador seguindo o [`PROTOCOLO_DE_TESTE.md`](PROTOCOLO_DE_TESTE.md). Feche o emulador antes de
   montar de novo, porque ele prende os arquivos.

## 3. Publicar uma versão nova

### Preparar

1. Escolha o número. Correção de texto muda o último (`0.2.1`), recurso novo muda o do meio (`0.3.0`).
2. A tela inicial do jogo mostra a versão. Troque `VERSAO` em `work/shared/levantamento/logo_pt.py`, rode o programa e
   refaça o vídeo `logo_l5` como no passo 4.
3. Troque `versao` em [`release/ptbr/gera_pacote.py`](../release/ptbr/gera_pacote.py), atualize o
   [`LEIA-ME.txt`](../release/ptbr/LEIA-ME.txt) e escreva `release/ptbr/notas-vX.Y.Z.md`.
4. **Se algum vídeo mudou**, refaça o pacote de legendas e letreiros (uns 5 minutos):

   ```powershell
   python release/ptbr/gera_videos.py quadros
   ```

   ```powershell
   python release/ptbr/gera_videos.py junta
   ```

   Quando muda um letreiro dentro da imagem, rode também `gera_videos.py grava` entre os dois e copie os
   `.novo` para `video/pt/`. Os dois aceitam um trecho do nome do vídeo, para refazer só ele.
5. Gere o pacote (uns 5 minutos):

   ```powershell
   python release/ptbr/gera_pacote.py work/shared/release_v32/es work/shared/teste_pt/romfs work/shared/base_3ds/romfs work/shared/levantamento/video work/shared/teste_pt/pub/inazuma123-ptbr-vX.Y.Z
   ```
6. Instale o pacote numa pasta nova (item abaixo) e acrescente a lista das imagens em 4x. Ela usa a posição das
   imagens no `archive.fa` instalado, que é diferente da montagem local. O `PYTHONPATH` precisa ter `tools/src`,
   `tools`, `work/shared/levantamento` e `work/shared/py_libs`. Se alguma imagem mudou, rode antes `hd_lista.py`,
   `hd_gera.py` e `hd_refina.py`:

   ```powershell
   python release/ptbr/gera_imagens.py work/shared/levantamento/hd_lista.pkl work/shared/levantamento/hd/pacote PASTA_INSTALADA/luma/titles/00040000000BB800/romfs/archive.fa work/shared/teste_pt/pub/inazuma123-ptbr-vX.Y.Z
   ```

### Conferir antes de publicar

- [ ] Instalar o pacote de verdade, numa pasta nova, com `instalar.py` e `--jogo`. Ele confere o SHA-256 do
      resultado e só termina com "Pronto!" se tudo bater.
- [ ] Abrir o resultado no emulador: menu, um diálogo e um vídeo.
- [ ] Olhar o conteúdo do zip: só `LEIA-ME.txt`, os dois `.bat`, `instalar.py`, `videos.py`, `imagens.py` e `dados/`. Nenhum
      `.fa`, `.moflex`, `.cro`, `.3ds` ou `.cia`.
- [ ] Rodar as guardas e os testes:

```powershell
python -X utf8 -m ie123kit.nucleo.compat.guardia todo
```

```powershell
python -X utf8 -m pytest tools/tests -m "not requiere_rom" -q
```

### Enviar

1. Confira `git status` e `git ls-files`, faça o commit e envie o branch.
2. Compacte a pasta do pacote e crie o `SHA256SUMS.txt`.
3. Crie a versão. Enquanto faltarem testes no console e na história completa, use `--prerelease`:

   ```powershell
   gh release create ptbr-vX.Y.Z inazuma123-ptbr-vX.Y.Z.zip SHA256SUMS.txt -R davimedio01/inazuma-eleven-123-portugues --target COMMIT --prerelease --title "TÍTULO" --notes-file release/ptbr/notas-vX.Y.Z.md
   ```

4. Baixe o zip publicado e compare o SHA-256.
5. Atualize [`ESTADO.md`](ESTADO.md) e [`PENDENCIAS.md`](PENDENCIAS.md).

Uma versão publicada pode já ter sido baixada. Para corrigir algo, publique outro número em vez de trocar o
arquivo.

## Pedir a uma IA

Abra o Claude Code (ou outro agente) **na pasta do projeto, no computador que tem a `work/`**. Ele lê
[`CLAUDE.md`](../CLAUDE.md) e [`AGENTS.md`](../AGENTS.md) sozinho. Uma sessão na nuvem só enxerga o repositório:
serve para documentação e código, não para montar.

Exemplos de pedido:

- "Siga o `docs/GUIA_DEPLOY.md` e corrija este diálogo: *(texto errado)* deve ser *(texto certo)*. Monte, teste
  no Azahar e me mostre uma imagem."
- "Monte e publique a versão 0.2.1 seguindo o `docs/GUIA_DEPLOY.md`. Mostre as notas antes de publicar."
- "Instale a versão publicada mais nova na pasta X, como um usuário faria, e diga se algo falhou."

Regras para a IA:

- Publicar, apagar versões e enviar para o branch principal só com pedido do usuário.
- Nunca colocar no Git nem no pacote algo que esteja em `work/`, `Roms/` ou no jogo.
- Não contornar uma verificação que falhou. Corrigir a causa ou avisar.
- Dizer o que foi testado no jogo e o que só foi conferido por programa.
- Fechar só os programas que ela mesma abriu e não apagar jogos salvos.

## O que guardar em backup

O GitHub **não** tem a tradução completa. Se o disco falhar, perde-se o que está em
`work/shared/levantamento/`, cerca de 3 GB. O essencial são as pastas `leg/`, `img/`, `video/pt/` e
`video/ass/`, e os programas `.py`. Guarde uma cópia em outro disco ou numa nuvem **privada**.
