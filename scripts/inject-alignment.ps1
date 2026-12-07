$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$targets = @()
$targets += Get-ChildItem -LiteralPath $root -File -Filter '*.html'
$targets += Get-ChildItem -LiteralPath (Join-Path $root 'guides') -File -Filter '*.html'
$targets += Get-ChildItem -LiteralPath (Join-Path $root 'freetools') -File -Filter '*.html'
foreach ($file in $targets) {
    $content = [IO.File]::ReadAllText($file.FullName)
    if ($content -match '/assets/i18n-alignment\.css') { continue }
    $content = $content -replace '<link rel="stylesheet" href="/assets/i18n-refinement\.css">', '<link rel="stylesheet" href="/assets/i18n-refinement.css"><link rel="stylesheet" href="/assets/i18n-alignment.css">'
    [IO.File]::WriteAllText($file.FullName, $content, [Text.UTF8Encoding]::new($false))
}
