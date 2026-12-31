#!/usr/bin/env bash
# =============================================================================
# rebuild.sh
#
# Rebuilds the lvgl_micropython firmware .bin for the
# Waveshare ESP32-S3-Touch-LCD-7B without re-cloning the repository.
#
# If the lvgl_micropython/ checkout is missing (fresh clone of this repo) it
# falls back to the initial clone + build by delegating to
# scripts/setup_and_build.sh, so it is safe to run on a fresh checkout too.
# =============================================================================

set -e
set -u
set -o pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LVGL_DIR="${SCRIPT_DIR}/lvgl_micropython"
FROZEN_MANIFEST="${SCRIPT_DIR}/frozen/manifest.py"

SETUP_SCRIPT="${SCRIPT_DIR}/scripts/setup_and_build.sh"

if [ ! -d "${LVGL_DIR}" ]; then
    # No checkout yet: fall back to the full clone + build.
    if [ -f "${SETUP_SCRIPT}" ]; then
        echo "==> ${LVGL_DIR} not found"
        echo "==> running the initial setup + build via ${SETUP_SCRIPT}"
        exec bash "${SETUP_SCRIPT}"
    else
        echo "ERROR: ${LVGL_DIR} not found and ${SETUP_SCRIPT} is missing." >&2
        echo "       Cannot perform the initial clone/build." >&2
        exit 1
    fi
fi

cd "${LVGL_DIR}"

echo "==> Rebuilding lvgl_micropython firmware for ESP32-S3..."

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

BIN_FILE="$(ls -1 "${LVGL_DIR}"/build/lvgl_micropy_*.bin 2>/dev/null | head -n 1 || true)"
if [ -n "${BIN_FILE}" ]; then
    echo "==> Rebuild complete: ${BIN_FILE}"
else
    echo "==> Rebuild finished but no merged .bin was found in ${LVGL_DIR}/build/"
fi
