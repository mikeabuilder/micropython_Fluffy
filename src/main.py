# =============================================================================
# src/main.py
#
# LVGL smoke test for the Waveshare ESP32-S3-Touch-LCD-7B.
#
# Display + touch initialisation lives in board.py; simply importing `board`
# brings the RGB panel and the GT911 touch controller up and registers them with
# LVGL. This file only starts the LVGL task handler and draws an interactive
# test screen so rendering and touch can be verified after flashing.
#
# Relies on the frozen modules that this firmware is built with (see
# scripts/setup_and_build.sh / rebuild.sh):
#     lcd_bus, rgb_display, gt911, task_handler, lvgl, machine, i2c
# =============================================================================

import board          # side-effect: initialises display + touch for LVGL
import task_handler
import lvgl as lv


# Keep the task handler referenced for the lifetime of the program.
_alive = []


def _build_ui():
    """Create the test screen: labels, a centred button and its click handler."""
    scrn = lv.screen_active()
    scrn.set_style_bg_color(lv.color_hex(0x101418), 0)

    hint = lv.label(scrn)
    hint.set_text("lvgl_micropython - ESP32-S3-Touch-LCD-7B bring-up")
    hint.align(lv.ALIGN.TOP_MID, 0, 30)

    status = lv.label(scrn)
    status.set_text("status: ready")
    status.align(lv.ALIGN.BOTTOM_MID, 0, -40)

    btn = lv.button(scrn)
    btn.set_size(280, 100)
    btn.align(lv.ALIGN.CENTER, 0, 0)

    btn_lbl = lv.label(btn)
    btn_lbl.set_text("TAP ME")
    btn_lbl.center()

    def _on_clicked(event):
        status.set_text("status: button pressed!")

    btn.add_event_cb(_on_clicked, lv.EVENT.CLICKED, None)

    return btn, status


def main():
    # Importing `board` has already initialised the display and touch.
    print("Display  :", board.display)
    print("Touch    :", board.touch)

    # Start the LVGL task handler (runs lv.timer_handler() in the background).
    th = task_handler.TaskHandler()
    _alive.append(th)

    # Draw the test UI.
    _build_ui()

    print("Bring-up complete. The UI should be visible and touch should work.")


if __name__ == "__main__":
    main()
