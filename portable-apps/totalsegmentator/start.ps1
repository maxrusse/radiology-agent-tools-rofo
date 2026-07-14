param(
    [int]$Port = 8765,
    [string]$HostAddress = "127.0.0.1"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvRoot = Join-Path $RepoRoot ".venv"
$Python = Join-Path $VenvRoot "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Projektumgebung fehlt: $Python. Zuerst .\setup.ps1 ausführen."
}

Set-Location -LiteralPath $RepoRoot
& $Python -m uvicorn app.main:app --host $HostAddress --port $Port
