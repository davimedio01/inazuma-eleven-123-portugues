[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$repo = Split-Path $PSScriptRoot -Parent
$root = Join-Path $repo "work\shared\herramientas\media_tools"
$archive = Join-Path $root "mobipeg-windows-x86.zip"
$target = Join-Path $root "mobipeg-v2.1-x86"
# O arquivo da v2.1 foi trocado no GitHub; este é o hash publicado lá desde então.
$expected = "168E0CB04E83641A51FD5BF4734E31FD2D0CDA1F3945111DD9DE725FE1ACA17A"

if (Test-Path (Join-Path $target "ffmpeg.exe")) {
    Write-Host "mobipeg v2.1 x86 já está pronto em $target"
    exit 0
}
if (Test-Path $target) {
    throw "Existe uma instalação incompleta: $target"
}

New-Item -ItemType Directory -Force -Path $root | Out-Null
try {
    gh release download v2.1 --repo quatric/mobipeg `
        --pattern "mobipeg-windows-x86.zip" --dir $root --clobber
    $actual = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash
    if ($actual -ne $expected) {
        throw "Hash inesperado para o mobipeg: $actual"
    }
    Expand-Archive -LiteralPath $archive -DestinationPath $target
    if (-not (Test-Path (Join-Path $target "ffmpeg.exe")) -or
        -not (Test-Path (Join-Path $target "ffprobe.exe"))) {
        throw "O pacote não tem ffmpeg.exe e ffprobe.exe"
    }
    Write-Host "mobipeg v2.1 x86 pronto em $target"
}
finally {
    Remove-Item -LiteralPath $archive -Force -ErrorAction SilentlyContinue
}
