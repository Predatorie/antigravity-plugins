$ErrorActionPreference = "Stop"

# Register this repository in $env:USERPROFILE\.gemini\config\plugins.json using an absolute path.
# Safe to re-run: preserves existing entries and avoids duplicates.

$RepoDir = (Resolve-Path $PSScriptRoot).Path
$ConfigDir = Join-Path $env:USERPROFILE ".gemini\config"
$PluginsJson = Join-Path $ConfigDir "plugins.json"

New-Item -ItemType Directory -Force -Path $ConfigDir | Out-Null

$data = [ordered]@{}
if ((Test-Path $PluginsJson) -and ((Get-Item $PluginsJson).Length -gt 0)) {
    $parsed = Get-Content -Raw -Path $PluginsJson | ConvertFrom-Json
    foreach ($prop in $parsed.PSObject.Properties) {
        $data[$prop.Name] = $prop.Value
    }
}

$entries = @()
if ($data.Contains("entries") -and $null -ne $data["entries"]) {
    $entries = @($data["entries"])
}

$normalizedTarget = $RepoDir.TrimEnd('\', '/').ToLowerInvariant()
$exists = $false
foreach ($item in $entries) {
    if ($null -ne $item.path) {
        $existingPath = $item.path.TrimEnd('\', '/').ToLowerInvariant()
        if ($existingPath -eq $normalizedTarget) {
            $exists = $true
            break
        }
    }
}

if (-not $exists) {
    $entries += [ordered]@{ path = $RepoDir }
}

$data["entries"] = $entries
$json = $data | ConvertTo-Json -Depth 10
[System.IO.File]::WriteAllText($PluginsJson, $json + [Environment]::NewLine, (New-Object System.Text.UTF8Encoding $false))

Write-Host "Registered $RepoDir in $PluginsJson."
Write-Host "Antigravity will pick up all plugins automatically on the next turn."
