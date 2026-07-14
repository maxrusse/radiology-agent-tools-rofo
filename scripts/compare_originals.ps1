param(
    [Parameter(Mandatory = $true)]
    [string]$BosniakSource,
    [Parameter(Mandatory = $true)]
    [string]$TotalSegSource
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot

$ExcludedDirectories = @(".git", ".agents", ".runtime", ".pytest_cache", "__pycache__")
$ExcludedFiles = @("events.jsonl", "stderr.log", "pid.txt")
$TextExtensions = @(".css", ".html", ".js", ".json", ".md", ".ps1", ".py", ".txt", "")
$Errors = [System.Collections.Generic.List[string]]::new()

function Get-PublishableFiles([string]$Root) {
    Get-ChildItem -LiteralPath $Root -Recurse -File -Force -ErrorAction SilentlyContinue |
        Where-Object {
            $relative = $_.FullName.Substring($Root.Length).TrimStart("\")
            $parts = $relative -split "\\"
            -not ($parts | Where-Object { $_ -in $ExcludedDirectories }) -and
            $_.Name -notin $ExcludedFiles -and
            $_.Name -notlike "*_message.txt" -and
            $_.Extension -ne ".pyc"
        } |
        ForEach-Object { $_.FullName.Substring($Root.Length).TrimStart("\") }
}

function Get-NormalizedText([string]$Path, [switch]$RedactUsername) {
    $text = [System.IO.File]::ReadAllText($Path)
    if ($RedactUsername) {
        $privatePrefix = "C:\Users\$env:USERNAME"
        $text = $text.Replace($privatePrefix, "C:\Users\<USERNAME>")
    }
    return (($text -replace "`r`n", "`n").TrimEnd("`n") + "`n")
}

function Compare-Snapshot([string]$Name, [string]$Source, [string]$Snapshot) {
    if (-not (Test-Path -LiteralPath $Source -PathType Container)) {
        $Errors.Add("$Name source is missing: $Source")
        return
    }

    $sourceFiles = @(Get-PublishableFiles $Source | Sort-Object)
    $snapshotFiles = @(Get-ChildItem -LiteralPath $Snapshot -Recurse -File -Force |
        ForEach-Object { $_.FullName.Substring($Snapshot.Length).TrimStart("\") } |
        Sort-Object)

    foreach ($missing in @($sourceFiles | Where-Object { $_ -notin $snapshotFiles })) {
        $Errors.Add("$Name snapshot is missing publishable source file: $missing")
    }
    foreach ($extra in @($snapshotFiles | Where-Object { $_ -notin $sourceFiles })) {
        $Errors.Add("$Name snapshot contains extra file: $extra")
    }

    foreach ($relative in @($sourceFiles | Where-Object { $_ -in $snapshotFiles })) {
        $sourcePath = Join-Path $Source $relative
        $snapshotPath = Join-Path $Snapshot $relative
        $extension = [System.IO.Path]::GetExtension($relative).ToLowerInvariant()
        if ($extension -in $TextExtensions) {
            $expected = Get-NormalizedText $sourcePath -RedactUsername
            $actual = Get-NormalizedText $snapshotPath
            if ($expected -cne $actual) {
                $Errors.Add("$Name text differs beyond documented username redaction: $relative")
            }
        } else {
            $expectedHash = (Get-FileHash -LiteralPath $sourcePath -Algorithm SHA256).Hash
            $actualHash = (Get-FileHash -LiteralPath $snapshotPath -Algorithm SHA256).Hash
            if ($expectedHash -ne $actualHash) {
                $Errors.Add("$Name binary differs: $relative")
            }
        }
    }
}

Compare-Snapshot "Bosniak" (Resolve-Path -LiteralPath $BosniakSource).Path (Join-Path $RepoRoot "original-output\bosniak-calculator")
Compare-Snapshot "TotalSegmentator" (Resolve-Path -LiteralPath $TotalSegSource).Path (Join-Path $RepoRoot "original-output\totalsegmentator")

if ($Errors.Count -gt 0) {
    $Errors | ForEach-Object { Write-Error $_ }
    throw "Original snapshot comparison failed with $($Errors.Count) error(s)."
}

Write-Host "Original snapshots match both source folders after documented username redaction."
