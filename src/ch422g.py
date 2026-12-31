# =============================================================================
# src/ch422g.py
#
# Minimal MicroPython driver for the CH422G I2C I/O-expander as wired on the
# Waveshare ESP32-S3-Touch-LCD-7B.
#
# Protocol notes (verified against Waveshare's shipped io_extension.c/.h for
# this exact board):
#   * I2C slave address      : 0x24
#   * Direction ("mode") reg : 0x02   (write 0xFF -> all 8 pins are OUTPUT)
#   * Output data register   : 0x03   (bit value: 1 = pin HIGH, 0 = pin LOW)
#   * Every register write is a 2-byte transfer: [register, data].
#
# Pin / bit assignment (IMPORTANT):
#   The expander's physical outputs are labelled IO0..IO7 (0-based) in
#   Waveshare's code. The signals you named live on IO1..IO6, i.e. OUTPUT-
#   register BITS 1..6. Bit 0 has no assigned function on this board.
#
#       EXIO1  ->  CTP_RST     (capacitive touch reset)   bit 1
#       EXIO2  ->  DISP        (backlight enable)         bit 2
#       EXIO3  ->  LCD_RST     (LCD reset)                bit 3
#       EXIO4  ->  SDCS        (micro-SD chip select)     bit 4
#       EXIO5  ->  USB_SEL     (0 = USB, 1 = CAN)         bit 5
#       EXIO6  ->  LCD_VDD_EN  (LCD VDD/VCOM power)       bit 6
#
# The driver is deliberately generic: `i2c` only needs a writeto(addr, buf)
# method, which both the standard machine.I2C and the lvgl_micropython custom
# i2c.I2C.Bus provide.
# =============================================================================

from micropython import const
import time


CH422G_ADDR = const(0x24)

_REG_MODE = const(0x02)    # direction register  (0xFF = all outputs)
_REG_OUTPUT = const(0x03)  # output data register (1 = high, 0 = low)

# Output-register bit positions for the named 7B signals (see header).
BIT_CTP_RST = const(1)      # EXIO1 - touch reset
BIT_DISP = const(2)         # EXIO2 - backlight enable
BIT_LCD_RST = const(3)      # EXIO3 - LCD reset
BIT_SDCS = const(4)         # EXIO4 - SD card chip select
BIT_USB_SEL = const(5)      # EXIO5 - 0 = USB, 1 = CAN
BIT_LCD_VDD_EN = const(6)   # EXIO6 - LCD VDD/VCOM enable

_ALL_OUTPUTS = const(0xFF)


class CH422G:
    """Tiny CH422G driver covering the output-only use case of the 7B."""

    def __init__(self, i2c, addr=CH422G_ADDR):
        # `i2c` is any object exposing writeto(addr, buf) - a machine.I2C or
        # the custom i2c.I2C.Bus. We cache the last written value so the bit
        # helpers do not need a read-back.
        self._i2c = i2c
        self._addr = addr
        self._state = 0x00

        # Put every pin into push-pull output mode ...
        self.set_output_mode()
        # ... and start from a known, safe state (all low).
        self.write(0x00)

    # -- low level -----------------------------------------------------------
    def _write_reg(self, reg, value):
        self._i2c.writeto(self._addr, bytes((reg, value & 0xFF)))

    def set_output_mode(self):
        """Configure all 8 expander pins as outputs."""
        self._write_reg(_REG_MODE, _ALL_OUTPUTS)

    def write(self, value):
        """Write the whole 8-bit output register (1 = high, 0 = low)."""
        self._state = value & 0xFF
        self._write_reg(_REG_OUTPUT, self._state)

    @property
    def state(self):
        return self._state

    # -- bit helpers ---------------------------------------------------------
    def _set_bit(self, bit, level):
        if level:
            self._state |= (1 << bit)
        else:
            self._state &= ~(1 << bit)
        self._write_reg(_REG_OUTPUT, self._state)

    def set_pin(self, bit, level):
        """Drive output `bit` high (level=1) or low (level=0)."""
        self._set_bit(bit, 1 if level else 0)

    def get_pin(self, bit):
        return 1 if (self._state & (1 << bit)) else 0

    # -- named wrappers ------------------------------------------------------
    def ctp_rst(self, level):
        self._set_bit(BIT_CTP_RST, level)

    def disp(self, level):
        self._set_bit(BIT_DISP, level)

    def lcd_rst(self, level):
        self._set_bit(BIT_LCD_RST, level)

    def sdcs(self, level):
        self._set_bit(BIT_SDCS, level)

    def usb_sel(self, level):
        # level = 0 selects USB, level = 1 selects CAN.
        self._set_bit(BIT_USB_SEL, level)

    def lcd_vdd_en(self, level):
        self._set_bit(BIT_LCD_VDD_EN, level)

    # -- composite power-up helper -------------------------------------------
    def init_display_power(self, reset_assert_ms=20, reset_release_ms=120):
        """
        Power the panel up and bring its reset lines out of reset.

        Order matches the Waveshare demo:
          1. Micro-SD CS held high (inactive) so it stays out of the way.
          2. LCD VDD/VCOM enabled.
          3. USB selected (USB_SEL low).
          4. LCD_RST pulsed low then high (active-low reset).
          5. CTP_RST pulsed low then high (touch controller reset).

        The backlight (DISP) is intentionally left OFF here; turn it on AFTER
        the RGB display has been initialised.
        """
        self.sdcs(1)          # keep the SD card deselected
        self.usb_sel(0)       # route the USB peripheral to the Type-C port
        self.lcd_vdd_en(1)    # power the panel
        time.sleep_ms(20)

        # LCD reset pulse (active low: low = in reset).
        self.lcd_rst(0)
        time.sleep_ms(reset_assert_ms)
        self.lcd_rst(1)
        time.sleep_ms(reset_release_ms)

        # Touch controller reset pulse.
        self.ctp_rst(0)
        time.sleep_ms(reset_assert_ms)
        self.ctp_rst(1)
        time.sleep_ms(reset_release_ms)
