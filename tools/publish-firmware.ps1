# Build privately. The image embeds local Wi-Fi credentials.
# -OTA sends it directly to the controller on the LAN.
[CmdletBinding()]
param(
    [switch]$OTA,
    [switch]$Push
)

$ErrorActionPreference = "Stop"
if ($Push) { throw "Firmware contains Wi-Fi credentials. Public uploads are disabled." }

$Project    = (Resolve-Path "$PSScriptRoot\..").Path
$MainCpp    = Join-Path $Project "src\main.cpp"
$PioExe     = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"

# 1. Extract FW_VERSION.
$versionLine = Select-String -Path $MainCpp -Pattern 'FW_VERSION\s*=\s*"([^"]+)"' | Select-Object -First 1
if (-not $versionLine) { Write-Error "Could not find FW_VERSION in $MainCpp" }
$version = $versionLine.Matches[0].Groups[1].Value
Write-Host "FW_VERSION: $version"

# 2. Build.
Write-Host "--- building ---"
& $PioExe run -d $Project -e esp32dev | Select-Object -Last 6
if ($LASTEXITCODE -ne 0) { Write-Error "build failed" }

$binSrc = Join-Path $Project ".pio\build\esp32dev\firmware.bin"
if (-not (Test-Path $binSrc)) { Write-Error "firmware.bin not found at $binSrc" }

Write-Host "Private firmware image: $binSrc"
if ($OTA) {
    Remove-Item Env:PLATFORMIO_UPLOAD_FLAGS -ErrorAction SilentlyContinue
    & $PioExe run -d $Project -e esp32dev_ota -t upload
    if ($LASTEXITCODE -ne 0) { Write-Error "OTA upload failed" }
}
