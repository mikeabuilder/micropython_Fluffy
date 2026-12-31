# =============================================================================
# src/display.py
#
# RGB LCD driver for the Waveshare ESP32-S3-Touch-LCD-7B
# (ESP32-S3-WROOM-1-N16R8, 1024x600 RGB565 parallel panel).
#
# Wraps the frozen lvgl_micropython modules `lcd_bus` and `rgb_display` and
# adds the board specifics: the parallel RGB pin map, the panel timings, and
# backlight control through the CH422G expander (the backlight is not a plain
# GPIO on this board).
#
# Normally used through board.py, but the class is standalone:
#     import display
#     disp = display.Display(expander)
#     disp.init()
#     disp.backlight(True)
# =============================================================================

from micropython import const
import lcd_bus
import lvgl as lv
import rgb_display


# --- Panel geometry ----------------------------------------------------------
WIDTH = const(1024)
HEIGHT = const(600)

# --- Parallel RGB sync / clock pins ------------------------------------------
PIN_DE = const(5)
PIN_VSYNC = const(3)
PIN_HSYNC = const(46)
PIN_PCLK = const(7)

# --- 16-bit RGB565 data pins (LSB -> MSB, i.e. lcd_bus data0..data15) --------
#   data0..data4   -> Blue  (panel B3..B7)
#   data5..data10  -> Green (panel G2..G7)
#   data11..data15 -> Red   (panel R3..R7)
BLUE_PINS = (14, 38, 18, 17, 10)
GREEN_PINS = (39, 0, 45, 48, 47, 21)
RED_PINS = (1, 2, 42, 41, 40)
DATA_PINS = BLUE_PINS + GREEN_PINS + RED_PINS   # 16 entries -> data0..data15

# --- Panel timing (from the Waveshare ESP-IDF demo, rgb_lcd_port.cpp) ---------
PCLK_FREQ = const(16000000)   # 16 MHz (native Waveshare demo drives 30 MHz)
HSYNC_FRONT_PORCH = const(48)
HSYNC_BACK_PORCH = const(152)
HSYNC_PULSE_WIDTH = const(162)
VSYNC_FRONT_PORCH = const(3)
VSYNC_BACK_PORCH = const(13)
VSYNC_PULSE_WIDTH = const(45)


class Display:
    """1024x600 RGB565 panel with CH422G-managed backlight."""

    def __init__(self, expander=None, width=WIDTH, height=HEIGHT,
                 color_space=lv.COLOR_FORMAT.RGB565, rgb565_byte_swap=False):
        self._expander = expander
        self.width = width
        self.height = height

        # Parallel RGB bus (the bus is initialised by RGBDisplay's constructor).
        self._bus = lcd_bus.RGBBus(
            hsync=PIN_HSYNC,
            vsync=PIN_VSYNC,
            de=PIN_DE,
            pclk=PIN_PCLK,
            data0=DATA_PINS[0],
            data1=DATA_PINS[1],
            data2=DATA_PINS[2],
            data3=DATA_PINS[3],
            data4=DATA_PINS[4],
            data5=DATA_PINS[5],
            data6=DATA_PINS[6],
            data7=DATA_PINS[7],
            data8=DATA_PINS[8],
            data9=DATA_PINS[9],
            data10=DATA_PINS[10],
            data11=DATA_PINS[11],
            data12=DATA_PINS[12],
            data13=DATA_PINS[13],
            data14=DATA_PINS[14],
            data15=DATA_PINS[15],
            freq=PCLK_FREQ,
            hsync_front_porch=HSYNC_FRONT_PORCH,
            hsync_back_porch=HSYNC_BACK_PORCH,
            hsync_pulse_width=HSYNC_PULSE_WIDTH,
            vsync_front_porch=VSYNC_FRONT_PORCH,
            vsync_back_porch=VSYNC_BACK_PORCH,
            vsync_pulse_width=VSYNC_PULSE_WIDTH,
            pclk_active_low=True,          # == Waveshare's pclk_active_neg = 1
        )

        # The LVGL display object (registers itself with LVGL on creation).
        self.rgb = rgb_display.RGBDisplay(
            data_bus=self._bus,
            display_width=width,
            display_height=height,
            color_space=color_space,
            rgb565_byte_swap=rgb565_byte_swap,
        )

    def init(self):
        """Power the panel and start the RGB refresh."""
        self.rgb.set_power(True)
        self.rgb.init()

    def set_power(self, on):
        self.rgb.set_power(on)

    def backlight(self, on):
        """Turn the backlight on (1) / off (0) via the CH422G DISP output."""
        if self._expander is not None:
            self._expander.disp(1 if on else 0)

    def __repr__(self):
        return "Display({}x{})".format(self.width, self.height)
