$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$Errors = [System.Collections.Generic.List[string]]::new()
$relativeFiles = @(& git -C $RepoRoot ls-files -co --exclude-standard)
if ($LASTEXITCODE -ne 0) {
    throw "git ls-files failed; repository policy could not be evaluated."
}
$files = @($relativeFiles | ForEach-Object { Get-Item -LiteralPath (Join-Path $RepoRoot $_) })

$forbiddenExtensions = @(".dcm", ".nii", ".pt", ".pth", ".ckpt", ".pyc")
$forbiddenNames = @("events.jsonl", "pid.txt", "stderr.log")
$maxBytes = 5MB

foreach ($file in $files) {
    $relative = $file.FullName.Substring($RepoRoot.Length).TrimStart("\")
    $lowerName = $file.Name.ToLowerInvariant()
    $lowerPath = $relative.ToLowerInvariant()

    if ($file.Extension.ToLowerInvariant() -in $forbiddenExtensions -or $lowerName.EndsWith(".nii.gz")) {
        $Errors.Add("Forbidden medical/model/cache file: $relative")
    }
    if ($file.Name -in $forbiddenNames -or $lowerName.EndsWith("_message.txt") -or $lowerName.EndsWith(".log") -or $lowerName.EndsWith(".pid")) {
        $Errors.Add("Forbidden run artifact: $relative")
    }
    if ($lowerPath -match "(^|\\)(\.runtime|\.pytest_cache|__pycache__)(\\|$)") {
        $Errors.Add("Forbidden runtime/cache path: $relative")
    }
    if ($file.Length -gt $maxBytes) {
        $Errors.Add("File exceeds 5 MiB repository limit: $relative ($($file.Length) bytes)")
    }
}

$privatePath = "C:\Users\" + "Max"
$secretPatterns = @(
    ("gh" + "p_[A-Za-z0-9]{20,}"),
    ("github" + "_pat_[A-Za-z0-9_]{20,}"),
    ("sk" + "-[A-Za-z0-9]{20,}"),
    ("AK" + "IA[0-9A-Z]{16}"),
    "-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"
)
$completionLabel = "fi" + "nal"
$audienceLabel = "review" + "ers"
$sourceClaimLabel = "auth" + "entic"
$companionLabel = "comp" + "anion repository"
$germanCompanionLabel = "begleit" + "repository"
$forbiddenPhrases = @(
    "for $audienceLabel",
    "für $audienceLabel",
    "$sourceClaimLabel $completionLabel",
    "$completionLabel snapshots",
    "$completionLabel versions",
    ($completionLabel + "stand"),
    ($completionLabel + "stände"),
    ($completionLabel + "quellen"),
    ($completionLabel + "ordner"),
    ($completionLabel + "-lauf"),
    $companionLabel,
    $germanCompanionLabel
)

foreach ($file in $files) {
    if ($file.Length -gt 2MB) { continue }
    try {
        $content = [System.IO.File]::ReadAllText($file.FullName)
    } catch {
        continue
    }
    $relative = $file.FullName.Substring($RepoRoot.Length).TrimStart("\")
    if ($content.Contains($privatePath)) {
        $Errors.Add("Unredacted personal Windows path in: $relative")
    }
    foreach ($pattern in $secretPatterns) {
        if ($content -match $pattern) {
            $Errors.Add("Potential secret in: $relative")
            break
        }
    }
    $lowerContent = $content.ToLowerInvariant()
    foreach ($phrase in $forbiddenPhrases) {
        if ($lowerContent.Contains($phrase)) {
            $Errors.Add("Meta-language in public repository file: $relative ($phrase)")
        }
    }
}

if (Test-Path -LiteralPath (Join-Path $RepoRoot "CITATION.cff")) {
    $Errors.Add("CITATION.cff must not be added until authorship and publication metadata are established.")
}

$manifestPath = Join-Path $RepoRoot "original-output\SHA256SUMS.txt"
if (-not (Test-Path -LiteralPath $manifestPath)) {
    $Errors.Add("Missing original-output/SHA256SUMS.txt")
} else {
    foreach ($line in [System.IO.File]::ReadLines($manifestPath)) {
        if (-not $line.Trim()) { continue }
        if ($line -notmatch "^([A-Fa-f0-9]{64})  (.+)$") {
            $Errors.Add("Malformed manifest line: $line")
            continue
        }
        $expected = $Matches[1].ToUpperInvariant()
        $relative = $Matches[2].Replace("/", "\")
        $path = Join-Path (Join-Path $RepoRoot "original-output") $relative
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
            $Errors.Add("Manifest target missing: $relative")
            continue
        }
        $actual = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
        if ($expected -ne $actual) {
            $Errors.Add("Manifest hash mismatch: $relative")
        }
    }
}

$pagesRoot = Join-Path $RepoRoot "docs"
$pagesIndex = Join-Path $pagesRoot "index.html"
if (Test-Path -LiteralPath $pagesIndex) {
    $html = [System.IO.File]::ReadAllText($pagesIndex)
    foreach ($match in [regex]::Matches($html, '(?:href|src)="([^"#]+)"')) {
        $link = $match.Groups[1].Value
        if ($link -match '^(https?:|mailto:)') { continue }
        $target = [System.IO.Path]::GetFullPath((Join-Path $pagesRoot $link))
        if ($link.EndsWith("/")) { $target = Join-Path $target "index.html" }
        if (-not (Test-Path -LiteralPath $target)) {
            $Errors.Add("Broken local Pages link: $link")
        }
    }
}

$expectedImages = @{
    "docs\assets\bosniak-app.png" = "0107002AFF19B5638C13F96ADDA3AD503249E0886BDFB1B68256023162E0ACA6"
    "docs\assets\totalsegmentator-app.png" = "22057EC23E0DA99B460B5555806934BEB2B693ED38BE9080463840798052959B"
}
foreach ($entry in $expectedImages.GetEnumerator()) {
    $path = Join-Path $RepoRoot $entry.Key
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        $Errors.Add("Required application image is missing: $($entry.Key)")
        continue
    }
    $actual = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
    if ($actual -ne $entry.Value) {
        $Errors.Add("Application image hash mismatch: $($entry.Key)")
    }
}

if ($Errors.Count -gt 0) {
    $Errors | ForEach-Object { Write-Error $_ }
    throw "Repository verification failed with $($Errors.Count) error(s)."
}

Write-Host "Repository policy check passed for $($files.Count) files."
