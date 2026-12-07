$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$targets = @()
$targets += Get-ChildItem -LiteralPath $root -File -Filter '*.html'
$targets += Get-ChildItem -LiteralPath (Join-Path $root 'guides') -File -Filter '*.html'
$targets += Get-ChildItem -LiteralPath (Join-Path $root 'freetools') -File -Filter '*.html'

foreach ($file in $targets) {
    $content = [IO.File]::ReadAllText($file.FullName)
    if ($content -match '/assets/i18n\.js') { continue }
    $assetsPrefix = '/assets/'
    $injection = '<link rel="stylesheet" href="' + $assetsPrefix + 'i18n.css"><script src="' + $assetsPrefix + 'i18n.js"></script>'
    if ($content -match '</head>') {
        $content = $content -replace '</head>', ($injection + '</head>')
        [IO.File]::WriteAllText($file.FullName, $content, [Text.UTF8Encoding]::new($false))
    }
}
