# =============================================================================
# src/board.py
#
# Board bring-up for the Waveshare ESP32-S3-Touch-LCD-7B.
#
# Importing this module initialises the whole display/touch stack (analogous to
# a package __init__), so both are registered with LVGL and ready to use:
#
#     import board
#     board.display            # display.Display instance (LVGL screen)
#     board.touch              # touch.Touch instance (LVGL input device)
#     board.backlight(False)   # convenience wrapper
#
# It ties together:
#   * the shared I2C0 bus (SDA=8, SCL=9, 400 kHz),
#   * the CH422G expander  (power / reset / backlight),
#   * the display driver   (display.Display),
#   * the touch driver     (touch.Touch).
#
# Call board.deinit() to release the display and input device and reset state.
# =============================================================================

from micropython import const
import i2c
import ch422g

# Import the driver modules under private aliases so the exported singletons can
# use the friendly public names `display` and `touch`.
import display as _display_mod
import touch as _touch_mod


# --- Shared I2C0 bus ---------------------------------------------------------
I2C_HOST = const(0)
I2C_SDA = const(8)
I2C_SCL = const(9)
I2C_FREQ = const(400000)

# --- Public singletons (populated by init()) ---------------------------------
i2c_bus = None
expander = None
display = None
touch = None

_initialised = False


def init():
    """Power up and initialise the display + touch stack. Idempotent."""
    global i2c_bus, expander, display, touch, _initialised
    if _initialised:
        return

    # 1) Shared I2C bus (used by both the expander and the touch panel).
    i2c_bus = i2c.I2C.Bus(host=I2C_HOST, scl=I2C_SCL, sda=I2C_SDA, freq=I2C_FREQ)

    # 2) CH422G expander: output mode + panel power / reset sequence.
    expander = ch422g.CH422G(i2c_bus)
    expander.init_display_power()

    # 3) RGB display, then turn the backlight on.
    display = _display_mod.Display(expander)
    display.init()
    display.backlight(True)

    # 4) GT911 touch controller.
    touch = _touch_mod.Touch(i2c_bus, expander)
    touch.init()

    _initialised = True
    print("board: display ({}x{}) + GT911 touch ready".format(
        display.width, display.height))


def deinit():
    """Release the LVGL display/input device and reset the singletons."""
    global i2c_bus, expander, display, touch, _initialised

    try:
        if display is not None:
            display.rgb.deinit()
    except Exception:
        pass

    i2c_bus = None
    expander = None
    display = None
    touch = None
    _initialised = False


def backlight(on):
    """Convenience wrapper for the CH422G backlight (DISP) output."""
    if expander is not None:
        expander.disp(1 if on else 0)


# Bring the board up as soon as this module is imported, like a package
# __init__.py would.
init()
