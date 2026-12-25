# tools/jugar.ps1: abre a montagem no Azahar e, ao fechar o emulador, junta os erros da
# sessão em logs/runtime_errors.json e num relatório.
#
# Uso:  pwsh -File tools\jugar.ps1 [caminho\montagem.3ds]
#       Sem argumento, usa a montagem mais recente (work\build ou roms).
param(
    [string]$Build,
    [string]$Azahar = (Join-Path $env:ProgramFiles "Azahar\azahar.exe")
)

$ErrorActionPreference = "Stop"
$REPO   = Split-Path -Parent $PSScriptRoot
$LOG    = Join-Path $env:APPDATA "Azahar\log\azahar_log.txt"

if (-not (Test-Path $AZAHAR)) { Write-Error "Não encontrei o azahar.exe em $AZAHAR"; exit 1 }

# 1) escolher a montagem (a mais recente, se nenhuma for informada)
if (-not $Build) {
    $Build = Get-ChildItem "$REPO\work\build\*.3ds", "$REPO\roms\*ES*.3ds", "$REPO\roms\JUGAR*.3ds" `
                 -ErrorAction SilentlyContinue |
             Sort-Object LastWriteTime -Descending |
             Select-Object -First 1 -ExpandProperty FullName
}
if (-not $Build -or -not (Test-Path $Build)) {
    Write-Error "Não há montagem. Informe o caminho: tools\jugar.ps1 <montagem.3ds>"; exit 1
}
Write-Host "[jugar] Montagem: $Build" -ForegroundColor Cyan

# 2) guardar o registro anterior: o Azahar o substitui ao abrir de novo
if (Get-Process azahar -ErrorAction SilentlyContinue) {
    throw "O Azahar já está aberto. Feche a sessão anterior antes de abrir outra."
}
if (Test-Path $LOG) {
    $history = Join-Path $REPO "logs\sessions"
    New-Item -ItemType Directory -Force -Path $history | Out-Null
    Copy-Item -LiteralPath $LOG -Destination (Join-Path $history ("before-" + (Get-Date -Format "yyyyMMdd-HHmmss-fff") + ".log"))
}

# 3) abrir e ESPERAR o Azahar fechar
Write-Host "[jugar] Abrindo o Azahar... (feche o emulador quando terminar)" -ForegroundColor Cyan
Start-Process -FilePath $AZAHAR -ArgumentList "`"$Build`"" -Wait
while (Get-Process azahar -ErrorAction SilentlyContinue) { Start-Sleep -Seconds 1 }

# 4) juntar os erros da sessão
Write-Host "[jugar] Juntando os erros da sessão..." -ForegroundColor Cyan
$name = [IO.Path]::GetFileNameWithoutExtension($Build)
& python "$REPO\tools\harvest_log.py" --session $name
