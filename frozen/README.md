# `frozen/` - modules baked into the firmware

Anything under `frozen/modules/` is compiled to bytecode and **frozen into the
firmware image** during the build (no filesystem / RAM cost, and no `mpremote`
upload needed).

- **Add a module:** drop `my_module.py` into `frozen/modules/` and rebuild.
- **Import it normally:** `import my_module` (sub-directories become packages,
  e.g. `frozen/modules/sub/pkg.py` -> `import sub.pkg`).
- **How it's wired:** `scripts/setup_and_build.sh` and `rebuild.sh` pass
  `FROZEN_MANIFEST=frozen/manifest.py` to `make.py`.
- `manifest.py` itself is **not** frozen; only the contents of `modules/` are.

Rebuild with `./rebuild.sh` (or the VS Code **Build Firmware** task), then flash.

See `manifest.py` for advanced options (single files, optimisation levels,
pre-compiled `.mpy`, and micropython-lib packages).

> Frozen modules take precedence over the on-board filesystem. Keep files you
> iterate on quickly (like `src/main.py`) out of `frozen/` and upload them with
> the **Upload src/ to Board & Soft Reset** task instead.
