# Ferramentas da montagem em português

São os programas usados para montar a tradução, guardados como estão. Eles rodam a partir da raiz do
repositório e procuram os dados em `work/shared/levantamento/`, que não vai para o Git (Norma 2):
sem a ROM, a v3.2 extraída e os textos traduzidos, servem de referência.

| Programa | O que faz |
|---|---|
| `monta.py` (`tudo.sh`) | Monta o `archive.fa` e as CRO a partir da v3.2 |
| `dlg.py`, `monta_dlg.py`, `monta_dlg23.py` | Diálogos, objetivos e nomes de quem fala |
| `monta_tab1.py`, `monta_tab23.py`, `gamestring.py` | Tabelas: itens, golpes, jogadores, mensagens |
| `monta_cro.py`, `espaco_cro.py`, `cro_*.py` | Textos dentro das CRO e rotina de espaço entre letras |
| `ligas.py`, `pares.py`, `folga.py`, `caneta.py`, `pt_cod.py` | Códigos e larguras das letras |
| `img_*.py`, `ul*.py`, `logos.py`, `ajuda_let.py` | Imagens com texto |
| `img_creditos.py`, `logo_pt.py` | Créditos, tela da abertura e tela inicial da tradução |
| `audita_nomes.py` | Confere nos arquivos montados todos os nomes de jogador dos três jogos |
| `museu.py` | Títulos das músicas do Museu, no menu da coletânea |
| `legendas.py` | Lê os textos e os tempos das legendas do jogo e da v3.2 |
| `grava.py`, `codifica.py`, `todos.py` | Desenham as legendas e regravam os vídeos |
| `placas*.py` | Letreiros dentro dos vídeos |
| `cxi.py`, `so_cro.py` | Cópia de teste para o emulador |

O passo a passo da montagem está em [`docs/GUIA_DEPLOY.md`](../../../docs/GUIA_DEPLOY.md). Ao mudar um programa em
`work/shared/levantamento/`, copie-o para cá.
