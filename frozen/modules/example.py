# =============================================================================
# frozen/modules/example.py
#
# Sample FROZEN module. It exists only to prove that the freeze mechanism works
# and to show the expected style - delete or replace it with your own modules.
#
# Because this file is frozen into the firmware, it is importable from the REPL
# or from src/main.py WITHOUT any file existing on the board filesystem:
#
#     import example
#     print(example.GREETING)
#     print(example.add(2, 3))
# =============================================================================

GREETING = "Hello from a FROZEN module on the ESP32-S3!"


def add(a, b):
    return a + b
