# =============================================================================
# frozen/manifest.py
#
# MicroPython "freeze manifest" for this project.
#
# During a build, lvgl_micropython's make.py include()s this file into the
# generated build/manifest.py (see scripts/setup_and_build.sh and rebuild.sh,
# which pass FROZEN_MANIFEST=<this file> to make.py). Everything named here is
# compiled to bytecode and baked into the firmware image, so it is importable
# with no filesystem/RAM cost and does not need to be copied to the board with
# mpremote.
#
# PATH RESOLUTION: MicroPython's manifest processor chdir()s into this file's
# directory before executing it, and freeze() resolves relative paths against
# that directory. So the relative path below ("modules") points at
# frozen/modules/ on every machine - no absolute path is hardcoded.
#
# NOTE: Frozen modules are found BEFORE the on-board filesystem. Do NOT freeze a
# module that you also edit-and-upload with the "Upload src/ to Board" task
# (e.g. main.py) unless you intend the frozen copy to take precedence.
# =============================================================================

# Freeze every .py (compiled to .mpy) and .mpy under frozen/modules/.
# The directory name is dropped from the module name, so
# frozen/modules/foo.py is imported simply as `import foo`.
freeze("modules")

# --- Other supported forms, for reference ------------------------------------
# freeze("modules", "driver_x.py")           # freeze just one file
# freeze("modules", ["a.py", "b.py"])         # freeze a list of files
# freeze_as_mpy("modules", opt=3)            # force .py -> .mpy at optimisation 3
# freeze_mpy("prebuilt")                     # freeze already-compiled .mpy files
# include("$(MPY_LIB_DIR)/foo/manifest.py")  # pull in a micropython-lib package
