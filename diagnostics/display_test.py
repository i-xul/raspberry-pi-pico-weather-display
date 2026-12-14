"""Validate Pico Display Pack 2.0 initialization and rendering."""

import gc
import time

from picographics import (
    PicoGraphics,
    DISPLAY_PICO_DISPLAY_2,
    PEN_RGB565,
)

BACKLIGHT = 0.5

print("=== DISPLAY TEST ===")

gc.collect()
initial_heap = gc.mem_free()

print("Initial free heap:", initial_heap, "bytes")

display = PicoGraphics(
    display=DISPLAY_PICO_DISPLAY_2,
    pen_type=PEN_RGB565,
)

display.set_backlight(BACKLIGHT)

width, height = display.get_bounds()

print("Display width:", width)
print("Display height:", height)
print("Backlight:", BACKLIGHT)

BLACK = display.create_pen(0, 0, 0)
WHITE = display.create_pen(255, 255, 255)
RED = display.create_pen(255, 0, 0)
GREEN = display.create_pen(0, 255, 0)
BLUE = display.create_pen(0, 0, 255)

print("\n=== COLOR TEST ===")

for name, pen in (
    ("RED", RED),
    ("GREEN", GREEN),
    ("BLUE", BLUE),
    ("WHITE", WHITE),
    ("BLACK", BLACK),
):
    display.set_pen(pen)
    display.clear()
    display.update()

    print("Rendered:", name)
    time.sleep(1)

display.set_pen(BLACK)
display.clear()

display.set_pen(WHITE)
display.text(
    "Pico Weather Display",
    10,
    20,
    scale=2,
)

display.set_pen(GREEN)
display.text(
    "DISPLAY OK",
    10,
    80,
    scale=3,
)

display.set_pen(WHITE)
display.text(
    "{} x {}".format(width, height),
    10,
    140,
    scale=2,
)

display.text(
    "RGB565",
    10,
    170,
    scale=2,
)

display.update()

gc.collect()
final_heap = gc.mem_free()

print("\n=== FINAL RESULTS ===")
print("Initial free heap:", initial_heap, "bytes")
print("Final free heap:", final_heap, "bytes")
print("Observed heap reduction:", initial_heap - final_heap, "bytes")
print("Expected framebuffer size:", width * height * 2, "bytes")
print("Resolution check:", "PASS" if (width, height) == (320, 240) else "FAIL")
print("Rendering completed: YES")
print("Physical display verification: REQUIRED")
print("=== TEST COMPLETE ===")
