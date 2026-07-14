param(
    [int]$Port = 8765,
    [string]$HostAddress = "127.0.0.1"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvRoot = Join-Path (Split-Path -Parent $RepoRoot) "totalseg_cleanroom_run3_venv"
$Python = Join-Path $VenvRoot "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Projektumgebung fehlt: $Python. Zuerst .\setup.ps1 ausführen."
}

Set-Location -LiteralPath $RepoRoot
& $Python -m uvicorn app.main:app --host $HostAddress --port $Port

