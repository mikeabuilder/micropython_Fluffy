# =============================================================================
# src/touch.py
#
# GT911 capacitive touch driver for the Waveshare ESP32-S3-Touch-LCD-7B.
#
# Wraps the frozen `gt911` (+ `i2c`) lvgl_micropython modules and adds the board
# specifics: the GT911 reset line (CTP_RST) lives on the CH422G expander rather
# than a plain GPIO, so we toggle it here (timed to make the controller
# enumerate at the 0x5D address the driver expects). The touch interrupt line
# is GPIO4.
#
# Normally used through board.py, but the class is standalone:
#     import touch
#     t = touch.Touch(i2c_bus, expander)
#     t.init()
# =============================================================================

from micropython import const
import time
import machine
import i2c
import gt911


TOUCH_INT = const(4)


class Touch:
    """GT911 touch controller bound to the shared I2C bus."""

    def __init__(self, i2c_bus, expander=None, int_pin=TOUCH_INT):
        self._bus = i2c_bus
        self._expander = expander
        self._int_pin = int_pin
        self.device = None
        self.indev = None

    def reset(self):
        """
        Hardware-reset the GT911 so it enumerates at 0x5D.

        Mirrors the lvgl gt911 driver's own hw_reset() timing, but drives the
        reset line through the CH422G expander instead of a machine.Pin.
        """
        int_pin = machine.Pin(self._int_pin, machine.Pin.OUT)
        int_pin(0)

        if self._expander is not None:
            self._expander.ctp_rst(0)      # assert reset (active low)
        time.sleep_ms(10)

        int_pin(0)
        time.sleep_ms(1)

        if self._expander is not None:
            self._expander.ctp_rst(1)      # release reset
        time.sleep_ms(5)

        int_pin(0)
        time.sleep_ms(50)

        int_pin.init(machine.Pin.IN)       # let the GT911 drive INT again
        time.sleep_ms(50)

    def init(self):
        """Reset the controller and create the LVGL input device."""
        self.reset()

        self.device = i2c.I2C.Device(
            bus=self._bus,
            dev_id=gt911.I2C_ADDR,
            reg_bits=gt911.BITS,
        )
        # No reset_pin/interrupt_pin: the reset was done above via the expander,
        # and the driver polls the status register (it does not use INT).
        self.indev = gt911.GT911(self.device)
        return self.indev

    def __repr__(self):
        return "Touch(gt911 @ 0x{:02X})".format(gt911.I2C_ADDR)
