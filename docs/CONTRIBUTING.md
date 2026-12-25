# Como contribuir

Obrigado por querer ajudar.

## Regras

1. **Nunca envie ROMs nem conteúdo extraído** (ver [`LEGAL.md`](../LEGAL.md)). O `.gitignore` bloqueia esses
   arquivos; não desative.
2. **Respeite o glossário** em `translation/shared/glossary/ptbr_*.csv`. Consulte antes de criar uma tradução.
3. **Uma coisa por commit ou pull request.** Facilita a revisão.

## Relatar um erro de tradução

Os issues estão desativados neste fork; use um pull request ou fale com o mantenedor. Diga:

- o jogo e a versão (IE1, IE2 Fire ou Blizzard, IE3 Spark, Bomber ou The Ogre) e a versão da tradução;
- onde aparece: capítulo, personagem, menu ou vídeo;
- o texto que saiu e como deveria ser;
- se foi no 3DS ou no emulador, e uma foto ou captura, se puder.

## Estilo

- Português do Brasil, natural e falado. São adolescentes jogando bola: "a gente" e "você" cabem bem.
- Nomes japoneses na ordem original, sobrenome primeiro (Endou Mamoru). Vogais longas escritas com "ou" e "uu".
- Golpes em japonês com letras latinas. Os de nome em inglês ficam em inglês (God Hand).
- Termos: Football Frontier (não "Futebol"), Raimon, Teikoku. PG são os Pontos de Garra e PT, os Pontos de
  Técnica.
- Não traduza nem apague códigos do jogo: `%s`, `%d`, `\n`, `\f`.

## Tamanho dos textos

Muitos campos têm limite de letras ou de bytes. Os principais estão em [`LICOES.md`](LICOES.md). Diálogo que não
cabe se reparte em mais caixas; não se corta.

## Onde o texto é editado

Os diálogos completos não ficam no repositório. O mantenedor aplica as correções na pasta `work/`, como descrito
em [`GUIA_DEPLOY.md`](GUIA_DEPLOY.md#onde-editar). Mudanças no glossário e no código podem vir por pull request.
