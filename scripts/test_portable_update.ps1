$ErrorActionPreference = 'Stop'
$root = Join-Path (Split-Path $PSScriptRoot) ('work\update_test_' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $target = Join-Path $root 'installed'
    $pack = Join-Path $root 'package'
    New-Item -ItemType Directory -Path "$target\_internal", "$target\data", "$pack\payload\_internal" | Out-Null
    [IO.File]::WriteAllText("$target\Muse2API_Studio.exe", 'old exe')
    [IO.File]::WriteAllText("$target\_internal\module.txt", 'old module')
    [IO.File]::WriteAllText("$target\.env", 'private configuration fixture')
    [IO.File]::WriteAllText("$target\data\accounts.json", 'private account fixture')
    [IO.File]::WriteAllText("$pack\payload\Muse2API_Studio.exe", 'new exe')
    [IO.File]::WriteAllText("$pack\payload\_internal\module.txt", 'new module')
    Copy-Item "$PSScriptRoot\apply_portable_update.ps1" "$pack\apply_portable_update.ps1"
    function Read-Host { param($Prompt) return $target }
    & "$pack\apply_portable_update.ps1"
    if ((Get-Content "$target\.env" -Raw) -ne 'private configuration fixture') { throw 'Configuration overwritten' }
    if ((Get-Content "$target\data\accounts.json" -Raw) -ne 'private account fixture') { throw 'Data overwritten' }
    if ((Get-Content "$target\Muse2API_Studio.exe" -Raw) -ne 'new exe') { throw 'EXE not replaced' }
    if ((Get-Content "$target\_internal\module.txt" -Raw) -ne 'new module') { throw 'Runtime not replaced' }
    $backup = @(Get-ChildItem $target -Directory -Filter 'backup_update_*')
    if ($backup.Count -ne 1 -or (Get-Content (Join-Path $backup[0].FullName 'Muse2API_Studio.exe') -Raw) -ne 'old exe') { throw 'Backup missing' }
    Write-Host 'PASS update installer: replaced EXE/runtime, saved backup, preserved .env/account data'
} finally {
    Remove-Item -LiteralPath $root -Recurse -Force
}
