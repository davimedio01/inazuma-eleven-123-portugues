# Vídeos e áudio

## Vídeos

São 140 arquivos `.moflex` dentro do `archive.fa`, com vídeo Mobiclip e **sem som**: a voz toca à parte, de um
arquivo `.SAD`.

- Imagem de 320x240 guardada **em pé** (240x320), 24 quadros por segundo.
- O byte de orientação de cada marca de sincronia tem de ser `0x16`. Com `0x06`, a imagem sai deitada errada. O
  mobipeg grava `0x06`; é preciso corrigir depois.
- O jogo tem arquivos de legenda (`movie/txt/*.dat`), mas **o 3DS não os mostra**. A legenda japonesa faz parte da
  imagem, na faixa preta de baixo. A tradução tem de ser desenhada no vídeo.
- Os tempos dos `.dat` são em **1/30 de segundo**, qualquer que seja a velocidade do vídeo. Tratá-los como quadros
  atrasa a legenda.

### Como os vídeos em português são feitos

1. Vídeo **japonês** de origem, para não regravar duas vezes o que a v3.2 já regravou.
2. A faixa de baixo é coberta de preto a partir da linha 206 (210 nos trailers `pv_`), e a legenda é escrita nela em
   Arial 15 negrito.
3. O mobipeg v2.1 x86 grava o resultado; depois se corrige o byte de orientação.

A regravação parte dos vídeos espanhóis em 15 casos com letreiro na imagem: a lousa do placar (`am0601`), o painel
de campeões (`a3m46a`) e os 13 logotipos das prévias do capítulo seguinte (`a2y*` e `a3y*`). O cartaz de `a3m31a`
parte do japonês. Sete vídeos não têm texto a traduzir e usam o arquivo japonês; os outros 3 dos 140 ficam como na
v3.2. Nas prévias do IE2 Fire (`a2y01` a `a2y03`) a v3.2 deixou o logotipo em japonês: `logo_fire.py` põe no lugar o da
tela de título. A tela inicial da tradução (`movie/logo_l5.moflex`) é da tela de cima: 240x400 em pé, a 30 quadros por segundo.
Ela é feita por `logo_pt.py` a partir do vídeo da v3.2.

Programas: `grava.py`, `codifica.py`, `todos.py` e `placas*.py`, em
[`release/ptbr/ferramentas/`](../release/ptbr/ferramentas/).

### Como vão no pacote público

[`gera_videos.py`](../release/ptbr/gera_videos.py) compara cada quadro pronto com o original e guarda só os blocos de
2x2 pontos que mudaram. Quadros com a mesma legenda usam o mesmo remendo. No fim são 4 MB para 130 vídeos.

[`videos.py`](../release/ptbr/videos.py), no computador de quem instala, abre o vídeo do usuário, aplica os remendos
e grava com o mobipeg. O SHA-256 de cada vídeo tem de ser igual ao da montagem, o que só acontece com a **mesma
versão do mobipeg** e uma única linha de execução por vídeo.

Formato de um remendo: `u8` fonte de base (0 japonês, 1 espanhol), `u16` número de trechos, trechos
`{u16 bloco inicial, u8 quantidade, u8 tipo}` e os pontos em YUV 4:2:0. O tipo 0 copia da outra fonte; o tipo 1 traz
pontos novos.

### Qualidade

O `qp` do mobipeg manda na qualidade: quanto menor, melhor e maior. Até a v0.2.1 os vídeos usavam de 18 a 26, para
ficar do tamanho dos originais, e as cores e os contornos perdiam. Desde a v0.3.0, `gera_videos.py regrava` começa
em 13 e só sobe se o vídeo passar dos valores mais altos que já existem no próprio jogo: média de 1880 kbps, pico de
5900 kbps em um segundo e quadro de 58000 bytes. Assim o 3DS nunca recebe mais dados do que os vídeos originais já
pedem. O comando pode ser interrompido e continua de onde parou. O `qp` de cada vídeo vai no pacote.

A resolução não muda: o formato do jogo é fixo em 320x240 (400x240 na tela de cima). ❌ Testado em 25/12/2026 com a
abertura do primeiro jogo em 640x480 e em 512x384: o jogo trava em tela preta nos dois casos.

✅ O que funciona é limpar o vídeo com IA **no tamanho original**: ampliar 2x com o Real-ESRGAN
(`realesr-animevideov3`), reduzir de volta a 320x240, devolver a faixa da legenda sem IA e codificar. Some o borrado da
compressão e os contornos ficam nítidos, no emulador e no 3DS. [`limpa_videos.py`](../release/ptbr/limpa_videos.py)
faz isso com os 140 vídeos, com os mesmos limites de qualidade acima, em cerca de 50 minutos numa RTX 4060, e
`compacta.py` põe o resultado em uma cópia do `archive.fa`. O pacote público não leva essa limpeza, porque o instalador
teria de repeti-la, igual byte a byte, na placa de vídeo de cada pessoa.

Nas **imagens** a mesma limpeza no tamanho original não compensa: quase nada muda, e os mapas perdem detalhe.

### Imagens em alta no Azahar

O Azahar troca texturas por versões maiores (`custom_textures=true`, pasta `load/textures/00040000000BB800/`). O nome
do arquivo é `tex1_<largura>x<altura>_<hash>_<formato>.png`, em que o hash é o **CityHash64 dos dados crus da textura no
CTPK** e o formato é o mesmo número do CTPK. Por isso o pacote sai direto do jogo montado, sem visitar as telas:
`hd_lista.py` lista e `hd_gera.py` amplia 4x. A IA desloca um pouco as cores, e o programa devolve as do original.
Depois é preciso rodar `hd_refina.py`: em letras miúdas a IA troca o desenho ("Drive" virava "Drivo"), e ele volta à
ampliação simples nesses pontos. O pacote contém arte do jogo, então não vai para o repositório. O filtro
de textura do próprio Azahar (Anime4K) quase não muda o resultado.

### mobipeg

- Usar a v2.1 para Windows **x86**. A x64 falhou com vídeos complexos.
- O arquivo da v2.1 foi trocado no GitHub depois que o projeto original o fixou. O hash atual é
  `168e0cb0…ca17a`, igual ao publicado lá, e está em `videos.py` e em `tools/setup_mobipeg.ps1`.
- Ele não tem os filtros `ass` nem o leitor de PNG. Por isso o instalador desenha os remendos em Python, e a
  montagem usa também um `ffmpeg` comum.

## Áudio

Esta tradução **não muda o áudio**: as vozes são as japonesas. Notas do projeto original, úteis se isso mudar:

- As vozes são arquivos `.SAD` (SADL) soltos na `romfs`, e podem ser trocadas por arquivos de mesmo nome. A
  frequência está no cabeçalho de cada um.
- Os bancos (`sound.pb`, `sound.pkb`, `.SED`, `.SWD`, `.SMD`) misturam efeitos, instrumentos e gritos. Não trocar
  inteiros.
- `tools/setup_vgmstream.ps1` baixa um leitor para conferir os `.SAD`.
