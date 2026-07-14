$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$OriginalRoot = Join-Path $RepoRoot "original-output"
$Manifest = Join-Path $OriginalRoot "SHA256SUMS.txt"

$lines = Get-ChildItem -LiteralPath $OriginalRoot -Recurse -File -Force |
    Where-Object { $_.FullName -ne $Manifest } |
    Sort-Object { $_.FullName.Substring($OriginalRoot.Length) } |
    ForEach-Object {
        $relative = $_.FullName.Substring($OriginalRoot.Length).TrimStart("\").Replace("\", "/")
        $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        "$hash  $relative"
    }

[System.IO.File]::WriteAllLines($Manifest, $lines, [System.Text.UTF8Encoding]::new($false))
Write-Host "Wrote $($lines.Count) entries to $Manifest"
