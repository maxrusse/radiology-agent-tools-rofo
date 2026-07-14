param(
    [switch]$WithoutSegmenter
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvRoot = Join-Path $RepoRoot ".venv"
$Python = Join-Path $VenvRoot "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $Python)) {
    python -m venv $VenvRoot
}

& $Python -m pip install -r (Join-Path $RepoRoot "requirements.txt")
if (-not $WithoutSegmenter) {
    & $Python -m pip install -r (Join-Path $RepoRoot "requirements-segmentation.txt")
}

Write-Host "Einrichtung abgeschlossen. Start: .\start.ps1"
