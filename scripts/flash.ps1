<#
.SYNOPSIS
    Erase and flash the lvgl_micropython firmware onto a
    Waveshare ESP32-S3-Touch-LCD-7B from native Windows (PowerShell).

.DESCRIPTION
    Prompts for the COM port (unless -Port is supplied), erases the flash and
    writes the merged .bin found in lvgl_micropython\build\ at offset 0x0.

    Note: the firmware must be built in WSL2 / the devcontainer, since make.py
    does not support native Windows compilation.

.PARAMETER Port
    Serial port, e.g. COM5. If omitted the script prompts for it.

.PARAMETER BinFile
    Path to the firmware .bin. If omitted the newest merged image in
    lvgl_micropython\build\ is used.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\flash.ps1 -Port COM5

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File .\scripts\flash.ps1
#>

[CmdletBinding()]
param(
    [string]$Port,
    [string]$BinFile
)

# Abort on the first error (the PowerShell analogue of bash `set -e`).
$ErrorActionPreference = 'Stop'

# --- Resolve paths -----------------------------------------------------------
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot  = Split-Path -Parent $ScriptDir
$BuildDir  = Join-Path $RepoRoot 'lvgl_micropython\build'

# --- Prompt for the COM port if it was not supplied --------------------------
if ([string]::IsNullOrWhiteSpace($Port)) {
    Write-Host 'Available serial ports:'
    [System.IO.Ports.SerialPort]::GetPortNames() | ForEach-Object { Write-Host "  $_" }
    $Port = Read-Host 'Enter the COM port for the ESP32-S3 (e.g. COM5)'
}

if ([string]::IsNullOrWhiteSpace($Port)) {
    throw 'No COM port supplied.'
}

# --- Locate the firmware binary if one was not supplied ----------------------
if ([string]::IsNullOrWhiteSpace($BinFile)) {
    $candidates = Get-ChildItem -Path $BuildDir -Filter 'lvgl_micropy_*.bin' -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending
    $oct = $candidates | Where-Object { $_.Name -match '_OCTFLASH' } | Select-Object -First 1
    $BinFile = if ($oct) { $oct.FullName } else { ($candidates | Select-Object -First 1).FullName }
}

if (-not $BinFile -or -not (Test-Path $BinFile)) {
    throw "Could not find the firmware .bin in '$BuildDir'. Build it first with scripts\setup_and_build.sh."
}

# --- Pick the esptool entry point (esptool.py or the newer esptool) ----------
$Esptool = $null
foreach ($exe in @('esptool.py', 'esptool')) {
    if (Get-Command $exe -ErrorAction SilentlyContinue) { $Esptool = $exe; break }
}
if (-not $Esptool) {
    throw 'esptool not found. Install it with:  py -m pip install esptool'
}

Write-Host "==> Port     : $Port"
Write-Host "==> Firmware : $BinFile"
Write-Host "==> Tool     : $Esptool"

# --- 1) Erase the whole flash ------------------------------------------------
Write-Host '==> Erasing flash...'
& $Esptool --chip esp32s3 --port $Port erase_flash
if ($LASTEXITCODE -ne 0) { throw 'erase_flash failed.' }

# --- 2) Write the merged firmware at offset 0x0 ------------------------------
#     --flash_mode dio   matches the N16 (quad-SPI) flash part
#     --flash_size 16MB  matches the 16 MB flash
Write-Host '==> Writing firmware...'
& $Esptool --chip esp32s3 --port $Port write_flash --flash_mode dio --flash_size 16MB 0x0 $BinFile
if ($LASTEXITCODE -ne 0) { throw 'write_flash failed.' }

Write-Host "==> Done. Open a REPL with:  mpremote connect $Port"
