#!/usr/bin/env bash
# =============================================================================
# scripts/flash.sh
#
# Erase and flash the lvgl_micropython firmware onto a
# Waveshare ESP32-S3-Touch-LCD-7B over USB serial.
# Works on Linux / macOS and from inside a devcontainer or WSL2 (usbipd).
#
# Usage:
#   scripts/flash.sh [PORT] [BIN_FILE]
#
#   PORT      serial device; defaults to /dev/ttyACM0
#   BIN_FILE  firmware .bin; defaults to the newest merged binary found in
#             lvgl_micropython/build/
# =============================================================================

set -e
set -u
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
BUILD_DIR="${REPO_ROOT}/lvgl_micropython/build"

# --- Arguments / defaults ----------------------------------------------------
PORT="${1:-/dev/ttyACM0}"
BIN_FILE="${2:-}"

# --- Locate the firmware binary if one was not supplied ----------------------
if [ -z "${BIN_FILE}" ]; then
    # Prefer the merged OCTFLASH image, then fall back to any merged image.
    BIN_FILE="$(ls -1 "${BUILD_DIR}"/lvgl_micropy_*_OCTFLASH.bin 2>/dev/null | head -n 1 || true)"
    if [ -z "${BIN_FILE}" ]; then
        BIN_FILE="$(ls -1 "${BUILD_DIR}"/lvgl_micropy_*.bin 2>/dev/null | head -n 1 || true)"
    fi
fi

if [ -z "${BIN_FILE}" ] || [ ! -f "${BIN_FILE}" ]; then
    echo "ERROR: could not find a firmware .bin." >&2
    echo "       Build it first with scripts/setup_and_build.sh, or pass the" >&2
    echo "       path explicitly:  scripts/flash.sh ${PORT} <firmware.bin>" >&2
    exit 1
fi

# --- Sanity check the serial device -----------------------------------------
if [ ! -e "${PORT}" ]; then
    echo "ERROR: serial port '${PORT}' does not exist." >&2
    echo "       Linux : ls /dev/ttyACM* /dev/ttyUSB*" >&2
    echo "       macOS : ls /dev/tty.usb*" >&2
    exit 1
fi

# --- Pick the esptool entry point (esptool.py or the newer esptool) ----------
if command -v esptool.py >/dev/null 2>&1; then
    ESPTOOL="esptool.py"
elif command -v esptool >/dev/null 2>&1; then
    ESPTOOL="esptool"
else
    echo "ERROR: esptool not found. Install it with:  pip install esptool" >&2
    exit 1
fi

echo "==> Port     : ${PORT}"
echo "==> Firmware : ${BIN_FILE}"
echo "==> Tool     : ${ESPTOOL}"

# --- 1) Erase the whole flash ------------------------------------------------
echo "==> Erasing flash..."
"${ESPTOOL}" --chip esp32s3 --port "${PORT}" erase_flash

# --- 2) Write the merged firmware at offset 0x0 ------------------------------
#     --flash_mode dio   matches the N16 (quad-SPI) flash part
#     --flash_size 16MB  matches the 16 MB flash
echo "==> Writing firmware..."
"${ESPTOOL}" --chip esp32s3 --port "${PORT}" \
    write_flash \
    --flash_mode dio \
    --flash_size 16MB \
    0x0 "${BIN_FILE}"

echo "==> Done. Reset the board and open a REPL with:"
echo "    mpremote connect ${PORT}"
