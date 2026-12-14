"""Validate simultaneous DHT22 measurements and display rendering."""

import gc
import time
import machine
import dht

from picographics import (
    PicoGraphics,
    DISPLAY_PICO_DISPLAY_2,
    PEN_RGB565,
)

DHT_PIN = 2
TEST_COUNT = 10
INTERVAL_SECONDS = 5
STARTUP_DELAY_SECONDS = 3
BACKLIGHT = 0.5

print("=== DHT22 AND DISPLAY INTEGRATION TEST ===")

sensor = dht.DHT22(machine.Pin(DHT_PIN))

display = PicoGraphics(
    display=DISPLAY_PICO_DISPLAY_2,
    pen_type=PEN_RGB565,
)

display.set_backlight(BACKLIGHT)

BLACK = display.create_pen(0, 0, 0)
WHITE = display.create_pen(255, 255, 255)
GRAY = display.create_pen(150, 150, 150)
ORANGE = display.create_pen(255, 160, 64)
BLUE = display.create_pen(80, 191, 255)
GREEN = display.create_pen(68, 221, 102)
RED = display.create_pen(255, 64, 64)

successful = 0
failed = 0

temperature_min = None
temperature_max = None
humidity_min = None
humidity_max = None


def render(index, temperature, humidity, sensor_ok, free_heap):
    display.set_pen(BLACK)
    display.clear()

    display.set_pen(WHITE)
    display.text("DHT22 + DISPLAY TEST", 10, 8, scale=2)

    display.set_pen(GRAY)
    display.line(10, 35, 310, 35)
    display.text("TEMPERATURE", 10, 42, scale=1)

    display.set_pen(ORANGE)

    if temperature is not None:
        display.text(
            "{:.1f} C".format(temperature),
            10,
            60,
            scale=4,
        )
    else:
        display.text("--.- C", 10, 60, scale=4)

    display.set_pen(GRAY)
    display.text("HUMIDITY", 10, 102, scale=1)

    display.set_pen(BLUE)

    if humidity is not None:
        display.text(
            "{:.1f} % RH".format(humidity),
            10,
            120,
            scale=4,
        )
    else:
        display.text("--.- % RH", 10, 120, scale=4)

    display.set_pen(GRAY)
    display.line(10, 162, 310, 162)

    display.set_pen(GREEN if sensor_ok else RED)
    display.text(
        "SENSOR OK" if sensor_ok else "SENSOR ERROR",
        10,
        170,
        scale=2,
    )

    display.set_pen(WHITE)
    display.text(
        "{}/{}".format(index, TEST_COUNT),
        245,
        170,
        scale=2,
    )

    display.text(
        "OK: {}  ERR: {}".format(successful, failed),
        10,
        193,
        scale=2,
    )

    display.set_pen(GRAY)
    display.text(
        "Free heap: {} KiB".format(free_heap // 1024),
        10,
        216,
        scale=2,
    )

    display.update()


gc.collect()
initial_heap = gc.mem_free()
minimum_heap = initial_heap

print("GPIO:", DHT_PIN)
print("Display resolution:", display.get_bounds())
print("Test count:", TEST_COUNT)
print("Initial free heap:", initial_heap, "bytes")

time.sleep(STARTUP_DELAY_SECONDS)

print("\n=== MEASUREMENTS ===")

for index in range(1, TEST_COUNT + 1):
    temperature = None
    humidity = None
    sensor_ok = False

    try:
        sensor.measure()

        temperature = sensor.temperature()
        humidity = sensor.humidity()

        if not (-40 <= temperature <= 80):
            raise ValueError("Temperature outside sensor range")

        if not (0 <= humidity <= 100):
            raise ValueError("Humidity outside sensor range")

        successful += 1
        sensor_ok = True

        if temperature_min is None or temperature < temperature_min:
            temperature_min = temperature

        if temperature_max is None or temperature > temperature_max:
            temperature_max = temperature

        if humidity_min is None or humidity < humidity_min:
            humidity_min = humidity

        if humidity_max is None or humidity > humidity_max:
            humidity_max = humidity

        print(
            "Test {}/{} | Temperature: {:.1f} C | Humidity: {:.1f} % RH".format(
                index,
                TEST_COUNT,
                temperature,
                humidity,
            )
        )

    except (OSError, ValueError) as error:
        failed += 1

        temperature = None
        humidity = None

        print(
            "Test {}/{} | ERROR: {}".format(
                index,
                TEST_COUNT,
                error,
            )
        )

    gc.collect()

    render(
        index,
        temperature,
        humidity,
        sensor_ok,
        gc.mem_free(),
    )

    gc.collect()
    minimum_heap = min(minimum_heap, gc.mem_free())

    if index < TEST_COUNT:
        time.sleep(INTERVAL_SECONDS)

gc.collect()
final_heap = gc.mem_free()

print("\n=== FINAL RESULTS ===")
print("Successful measurements:", successful)
print("Failed measurements:", failed)
print("Success rate: {:.1f} %".format(successful / TEST_COUNT * 100))

if successful > 0:
    print("Temperature minimum: {:.1f} C".format(temperature_min))
    print("Temperature maximum: {:.1f} C".format(temperature_max))
    print("Humidity minimum: {:.1f} % RH".format(humidity_min))
    print("Humidity maximum: {:.1f} % RH".format(humidity_max))

print("Initial free heap:", initial_heap, "bytes")
print("Minimum free heap:", minimum_heap, "bytes")
print("Final free heap:", final_heap, "bytes")
print("Observed heap reduction:", initial_heap - final_heap, "bytes")
print("Rendering completed: YES")
print("Physical display verification: REQUIRED")
print("Result:", "PASS" if successful == TEST_COUNT else "FAIL")
print("=== TEST COMPLETE ===")
