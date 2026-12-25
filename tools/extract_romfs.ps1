<#
.SYNOPSIS
  Extrai ExeFS e RomFS da ROM de 3DS (descriptografada) para a pasta work/.
.DESCRIPTION
  Precisa do 3dstool.exe em tools/bin/. A ROM precisa estar descriptografada (NoCrypto).
  Saída (ignorada pelo Git): work/shared/base_3ds/exefs, work/shared/base_3ds/romfs.
.EXAMPLE
  pwsh ./tools/extract_romfs.ps1
#>
[CmdletBinding()]
param(
  [string]$Rom = "roms\shared\Inazuma Eleven 1-2-3 - Endou Mamoru Densetsu.3ds",
  [string]$Out = "work\shared\base_3ds"
)
$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$rom  = Join-Path $repo $Rom
$out  = Join-Path $repo $Out
$tool = Join-Path $repo "tools\bin\3dstool.exe"

if (-not (Test-Path $tool)) { throw "Falta tools/bin/3dstool.exe - veja https://github.com/dnasdw/3dstool" }
if (-not (Test-Path $rom))  { throw "Não encontrei a ROM: $rom" }
New-Item -ItemType Directory -Force -Path $out | Out-Null

$cxi    = Join-Path $out "partition0.cxi"
$romfs  = Join-Path $out "romfs.bin"
$exefs  = Join-Path $out "exefs.bin"

Write-Host "==> 1/3 Extraindo a partição 0 (CXI/NCCH) do NCSD..."
& $tool -xtf 3ds $rom --header (Join-Path $out "ncsd_header.bin") -0 $cxi
if ($LASTEXITCODE -ne 0) { throw "o 3dstool falhou ao extrair a partição 0" }

Write-Host "==> 2/3 Extraindo ExeFS e RomFS da NCCH..."
& $tool -xtf cxi $cxi --header (Join-Path $out "ncch_header.bin") --exefs $exefs --romfs $romfs
if ($LASTEXITCODE -ne 0) { throw "o 3dstool falhou ao extrair exefs/romfs" }

Write-Host "==> 3/3 Abrindo RomFS e ExeFS em pastas..."
& $tool -xtf romfs $romfs --romfs-dir (Join-Path $out "romfs")
if ($LASTEXITCODE -ne 0) { throw "o 3dstool falhou ao abrir a romfs" }
& $tool -xtf exefs $exefs --exefs-dir (Join-Path $out "exefs")

Write-Host "Pronto. Arquivos em: $out\romfs e $out\exefs"
