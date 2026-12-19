$ErrorActionPreference = 'Stop'
$default = 'F:\museAPI\Muse2API_VI_Standalone_1.6.0'
$answer = Read-Host "Thu muc portable dang dung [$default]"
$target = if ([string]::IsNullOrWhiteSpace($answer)) { $default } else { $answer.Trim().Trim('"') }
$target = [IO.Path]::GetFullPath($target).TrimEnd('\')
$payload = Join-Path $PSScriptRoot 'payload'
if (!(Test-Path (Join-Path $target 'Muse2API_Studio.exe'))) { throw 'Khong tim thay Muse2API_Studio.exe trong thu muc da chon. Chua thay doi file.' }
$running = @(Get-CimInstance Win32_Process | Where-Object {
    $_.ExecutablePath -and $_.ExecutablePath.StartsWith($target + '\', [StringComparison]::OrdinalIgnoreCase)
})
if ($running.Count) { throw 'Hay dong GUI, dich vu va CMD Muse2API cu, sau do chay lai. Khong tu dung tien trinh.' }
$entries = @(Get-ChildItem -LiteralPath $payload -Force)
if (!$entries.Count -or !(Test-Path (Join-Path $payload 'Muse2API_Studio.exe')) -or !(Test-Path (Join-Path $payload '_internal'))) { throw 'Goi update thieu EXE/runtime.' }
if ($entries | Where-Object { $_.Name -eq 'data' -or $_.Name -eq '.env' -or $_.Name -match '^backup_' }) { throw 'Payload khong hop le.' }
$backup = Join-Path $target ('backup_update_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
New-Item -ItemType Directory -Path $backup | Out-Null
$moved = @()
$touched = @()
try {
    foreach ($entry in $entries) {
        $dest = Join-Path $target $entry.Name
        $touched += $entry.Name
        if (Test-Path -LiteralPath $dest) {
            Move-Item -LiteralPath $dest -Destination (Join-Path $backup $entry.Name)
            $moved += $entry.Name
        }
        Copy-Item -LiteralPath $entry.FullName -Destination $dest -Recurse -Force
    }
} catch {
    $original = $_
    foreach ($name in $touched) {
        $dest = Join-Path $target $name
        if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
    }
    foreach ($name in $moved) { Move-Item -LiteralPath (Join-Path $backup $name) -Destination (Join-Path $target $name) }
    throw $original
}
Write-Host "Cap nhat thanh cong. Backup: $backup"
Write-Host 'Da giu nguyen .env va data. Mo Muse2API_Studio.exe de chay ban moi.'
