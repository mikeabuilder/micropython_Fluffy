#!/usr/bin/env bash
# =============================================================================
# scripts/setup_and_build.sh
#
# Clones lvgl_micropython (WITHOUT --recursive, because make.py manages the
# submodules itself) and builds the MicroPython + LVGL firmware for the
# Waveshare ESP32-S3-Touch-LCD-7B:
#   ESP32-S3-WROOM-1-N16R8 (16 MB flash, 8 MB octal PSRAM),
#   1024x600 RGB LCD, GT911 touch, CH422G I2C I/O-expander.
#
# The first compile is slow (it fetches + configures ESP-IDF 5.5.1 and the
# submodules, then cross-compiles mpy-cross and the firmware); allow 20-40 min.
# =============================================================================

set -e          # abort on the first failing command
set -u          # abort when an unset variable is used
set -o pipefail # propagate failures through pipelines

# ----------------------------------------------------------------------------
# Resolve the repository root regardless of the current directory.
# ----------------------------------------------------------------------------
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

LVGL_DIR="${REPO_ROOT}/lvgl_micropython"
LVGL_REPO="https://github.com/lvgl-micropython/lvgl_micropython"

echo "==> Repository root  : ${REPO_ROOT}"
echo "==> lvgl_micropython : ${LVGL_DIR}"

# ----------------------------------------------------------------------------
# 1) Clone the binding if it is not already present.
#
#    IMPORTANT: do NOT pass --recursive and do NOT run any submodule init
#    command yourself. make.py checks out the exact submodule revisions it
#    needs; pre-initialising them breaks the build.
# ----------------------------------------------------------------------------
if [ ! -d "${LVGL_DIR}/.git" ]; then
    echo "==> Cloning ${LVGL_REPO}"
    git clone "${LVGL_REPO}" "${LVGL_DIR}"
else
    echo "==> lvgl_micropython already present, skipping clone"
    echo "    (to update to current master: delete ${LVGL_DIR} and re-run)"
fi

cd "${LVGL_DIR}"

# ----------------------------------------------------------------------------
# 2) Build the firmware for the Waveshare ESP32-S3-Touch-LCD-7B.
#
#    BOARD=ESP32_GENERIC_S3        generic ESP32-S3 target
#    BOARD_VARIANT=SPIRAM_OCT      octal PSRAM variant (R8)
#    --flash-size=16               16 MB flash (N16)
#    --octal-flash                 enable octal-flash / PSRAM build flags
#    DISPLAY=rgb_display           parallel RGB panel driver
#    INDEV=gt911                   GT911 capacitive touch driver
#    CONFIG_FREERTOS_HZ=1000       1 kHz scheduler tick
#    CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y   240 MHz CPU
#    FROZEN_MANIFEST=...           freeze frozen/modules/ into the firmware
#
#    Merged binary lands in:  lvgl_micropython/build/lvgl_micropy_*.bin
# ----------------------------------------------------------------------------
echo "==> Building lvgl_micropython for ESP32-S3 (this takes a long time)..."

# Freeze the modules in frozen/modules/ into the firmware image.
FROZEN_MANIFEST="${REPO_ROOT}/frozen/manifest.py"

python3 make.py esp32 \
    BOARD=ESP32_GENERIC_S3 \
    BOARD_VARIANT=SPIRAM_OCT \
    --flash-size=16 \
    --octal-flash \
    DISPLAY=rgb_display \
    INDEV=gt911 \
    CONFIG_FREERTOS_HZ=1000 \
    CONFIG_ESP_DEFAULT_CPU_FREQ_MHZ_240=y \
    FROZEN_MANIFEST="${FROZEN_MANIFEST}"

# ----------------------------------------------------------------------------
# 3) Report the produced firmware binary.
# ----------------------------------------------------------------------------
BIN_FILE="$(ls -1 "${LVGL_DIR}"/build/lvgl_micropy_*.bin 2>/dev/null | head -n 1 || true)"
if [ -n "${BIN_FILE}" ]; then
    echo "==> Build complete: ${BIN_FILE}"
    echo "    Flash it with:  scripts/flash.sh /dev/ttyACM0"
else
    echo "==> Build finished but no merged .bin was found in ${LVGL_DIR}/build/"
fi
