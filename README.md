# micropython_Fluffy

A reproducible build, flash and deployment workspace for a custom
[`lvgl_micropython`](https://github.com/lvgl-micropython/lvgl_micropython)
firmware targeting the **Waveshare ESP32-S3-Touch-LCD-7B**
(ESP32-S3-WROOM-1-N16R8: 16 MB flash, 8 MB octal PSRAM, 1024x600 RGB LCD,
GT911 capacitive touch, CH422G I2C I/O-expander).

## Layout

```
.devcontainer/   VS Code dev container (Ubuntu 22.04 + ESP-IDF toolchain)
.vscode/         tasks.json (build / flash / upload / REPL tasks)
scripts/         setup_and_build.sh, flash.sh (Linux/macOS), flash.ps1 (Windows)
src/             MicroPython files copied to the board at runtime
frozen/          MicroPython modules baked into the firmware image
rebuild.sh       rebuild the firmware .bin without re-cloning
```

## Runtime modules (`src/`)

These files are uploaded to the board filesystem (see the **Upload src/ to
Board & Soft Reset** task) and are what actually runs:

| File | Role |
|------|------|
| `board.py` | Board bring-up. Importing it initialises the shared I2C bus, the CH422G expander, the display and the touch controller, and exposes `board.display` / `board.touch` ready for LVGL. |
| `display.py` | RGB display driver (`display.Display`) — 1024x600 RGB565 bus, panel timings and CH422G backlight control. |
| `touch.py` | GT911 touch driver (`touch.Touch`) — I2C device creation plus hardware reset through the CH422G. |
| `ch422g.py` | CH422G I2C I/O-expander driver (power / reset / backlight / SD-CS / USB select). |
| `main.py` | Example app: imports `board`, starts the LVGL task handler and draws a test UI. |

Minimal usage:

```python
import board                # brings up the display + touch (registers with LVGL)
import task_handler
task_handler.TaskHandler()  # start the LVGL loop
# then build your UI with `lvgl`; board.display / board.touch are ready to use
```

## Quick start

Inside the dev container (or any Linux/WSL2 host with the ESP-IDF dependencies):

```bash
bash scripts/setup_and_build.sh          # clone lvgl_micropython + build
bash scripts/flash.sh /dev/ttyACM0       # erase + write the merged .bin
```

On native Windows (build in WSL2 / the dev container first):

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\flash.ps1 -Port COM5
```

In VS Code, `Terminal -> Run Task` provides: **Build Firmware**,
**Erase & Flash Firmware**, **Upload src/ to Board & Soft Reset** and
**Open Serial REPL**.

## Freezing modules into the firmware

Files placed in `frozen/modules/` are compiled to `.mpy` and **baked into the
firmware** during the build, so they cost no filesystem/RAM space and do not need
to be uploaded with `mpremote`.

1. Drop your module in `frozen/modules/` (e.g. `frozen/modules/my_driver.py`).
2. Rebuild: `./rebuild.sh` (or the **Build Firmware** task).
3. Import it as usual: `import my_driver`.

The build scripts pass `FROZEN_MANIFEST=frozen/manifest.py` to `make.py`. See
`frozen/manifest.py` for the manifest options (single files, optimisation
levels, pre-compiled `.mpy`, and micropython-lib packages).

> Frozen modules take precedence over the on-board filesystem, so keep files you
> iterate on (like `src/main.py`) out of `frozen/` and upload them with the
> **Upload src/ to Board** task instead.

