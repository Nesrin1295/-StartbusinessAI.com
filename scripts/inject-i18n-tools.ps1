$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$targets = @()
$targets += Get-ChildItem -LiteralPath $root -File -Filter '*.html'
$targets += Get-ChildItem -LiteralPath (Join-Path $root 'guides') -File -Filter '*.html'
$targets += Get-ChildItem -LiteralPath (Join-Path $root 'freetools') -File -Filter '*.html'
foreach ($file in $targets) {
    $content = [IO.File]::ReadAllText($file.FullName)
    if ($content -match '/assets/i18n-tools\.js') { continue }
    $content = $content -replace '<script src="/assets/i18n-content\.js"></script>', '<script src="/assets/i18n-content.js"></script><script src="/assets/i18n-tools.js"></script>'
    [IO.File]::WriteAllText($file.FullName, $content, [Text.UTF8Encoding]::new($false))
}
