<#
.SYNOPSIS
  Gera um .xdelta entre a ROM original e a ROM traduzida.
.DESCRIPTION
  Precisa do xdelta3.exe em tools/bin/. Script herdado do projeto em espanhol: a versão
  em português é distribuída com release/ptbr/gera_pacote.py.
.EXAMPLE
  pwsh ./tools/build_patch.ps1 -Translated "build\123_es.3ds"
#>
[CmdletBinding()]
param(
  [string]$Original   = "roms\shared\Inazuma Eleven 1-2-3 - Endou Mamoru Densetsu.3ds",
  [Parameter(Mandatory)] [string]$Translated,
  [string]$Patch = "patch\inazuma123-es.xdelta"
)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$orig = Join-Path $repo $Original
$new  = Join-Path $repo $Translated
$out  = Join-Path $repo $Patch
$tool = Join-Path $repo "tools\bin\xdelta3.exe"

if (-not (Test-Path $tool)) { throw "Falta tools/bin/xdelta3.exe" }
if (-not (Test-Path $orig)) { throw "Não encontrei a ROM original: $orig" }
if (-not (Test-Path $new))  { throw "Não encontrei a ROM traduzida: $new" }
New-Item -ItemType Directory -Force -Path (Split-Path $out -Parent) | Out-Null

Write-Host "==> Gerando: $out"
# -B 2147483648: janela do tamanho da ROM (2 GB). Sem isso o xdelta usa 64 MB e o arquivo
# sai enorme (uns 509 MB).
& $tool -e -f -B 2147483648 -s $orig $new $out
Write-Host "Pronto: $out"
