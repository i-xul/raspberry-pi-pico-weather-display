"""Validate concurrent DHT22, display and BLE operation."""

import bluetooth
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
TEST_COUNT = 60
INTERVAL_MS = 5000
BACKLIGHT = 0.5

IRQ_SCAN_RESULT = 5
MANUFACTURER_TYPE = 0xFF
RUUVI_MANUFACTURER_ID = 0x0499
RUUVI_DATA_FORMAT = 5

SCAN_INTERVAL_US = 30000
SCAN_WINDOW_US = 30000

packet_count = 0
ruuvi_packet_count = 0
latest_ruuvi_rssi = None

successful = 0
failed = 0


def irq_handler(event, data):
    global packet_count
    global ruuvi_packet_count
    global latest_ruuvi_rssi

    if event != IRQ_SCAN_RESULT:
        return

    addr_type, addr, adv_type, rssi, adv_data = data

    packet_count += 1

    index = 0

    while index < len(adv_data):
        length = adv_data[index]

        if length == 0:
            break

        end = index + length + 1

        if end > len(adv_data):
            break

        if (
            length == 27
            and adv_data[index + 1] == MANUFACTURER_TYPE
        ):
            manufacturer_id = (
                adv_data[index + 2]
                | (adv_data[index + 3] << 8)
            )

            if (
                manufacturer_id == RUUVI_MANUFACTURER_ID
                and adv_data[index + 4] == RUUVI_DATA_FORMAT
            ):
                ruuvi_packet_count += 1
                latest_ruuvi_rssi = rssi
                return

        index = end


print("=== FULL SYSTEM INTEGRATION TEST ===")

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


def render(index, temperature, humidity, sensor_ok, free_heap):
    display.set_pen(BLACK)
    display.clear()

    display.set_pen(WHITE)
    display.text("SYSTEM INTEGRATION", 10, 8, scale=2)

    display.set_pen(GRAY)
    display.line(10, 32, 310, 32)

    display.text("TEMPERATURE", 10, 40, scale=1)
    display.set_pen(ORANGE)

    temperature_text = (
        "{:.1f} C".format(temperature)
        if temperature is not None
        else "--.- C"
    )

    display.text(temperature_text, 10, 54, scale=3)

    display.set_pen(GRAY)
    display.text("HUMIDITY", 10, 85, scale=1)

    display.set_pen(BLUE)

    humidity_text = (
        "{:.1f} % RH".format(humidity)
        if humidity is not None
        else "--.- % RH"
    )

    display.text(humidity_text, 10, 99, scale=3)

    display.set_pen(GRAY)
    display.line(10, 130, 310, 130)

    display.set_pen(GREEN if sensor_ok else RED)

    display.text(
        "DHT OK: {} ERR: {}".format(successful, failed),
        10,
        138,
        scale=2,
    )

    display.set_pen(WHITE)

    display.text(
        "BLE: {}".format(packet_count),
        10,
        158,
        scale=2,
    )

    display.text(
        "RUUVI: {}".format(ruuvi_packet_count),
        10,
        178,
        scale=2,
    )

    display.set_pen(GRAY)

    display.text(
        "HEAP: {} KiB".format(free_heap // 1024),
        10,
        198,
        scale=2,
    )

    display.text(
        "TEST: {}/{}".format(index, TEST_COUNT),
        10,
        218,
        scale=2,
    )

    display.update()


ble = bluetooth.BLE()

try:
    ble.active(True)
    ble.irq(irq_handler)

    activation_ok = ble.active()

    print("BLE active:", activation_ok)
    print("Display resolution:", display.get_bounds())
    print("DHT22 GPIO:", DHT_PIN)
    print("Test count:", TEST_COUNT)
    print("Measurement interval:", INTERVAL_MS, "ms")

    ble.gap_scan(
        0,
        SCAN_INTERVAL_US,
        SCAN_WINDOW_US,
        False,
    )

    gc.collect()
    initial_heap = gc.mem_free()
    minimum_heap = initial_heap

    print("Initial free heap:", initial_heap, "bytes")

    time.sleep(3)

    test_start = time.ticks_ms()

    print("\n=== MEASUREMENTS ===")

    for index in range(1, TEST_COUNT + 1):
        cycle_start = time.ticks_ms()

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

        except (OSError, ValueError) as error:
            failed += 1

            temperature = None
            humidity = None

            print("DHT22 error:", error)

        gc.collect()

        render(
            index,
            temperature,
            humidity,
            sensor_ok,
            gc.mem_free(),
        )

        gc.collect()

        current_heap = gc.mem_free()
        minimum_heap = min(minimum_heap, current_heap)

        if index == 1 or index % 10 == 0:
            print(
                "Test {}/{} | DHT OK: {} | Errors: {} | BLE: {} | Ruuvi: {} | Free heap: {}".format(
                    index,
                    TEST_COUNT,
                    successful,
                    failed,
                    packet_count,
                    ruuvi_packet_count,
                    current_heap,
                )
            )

        elapsed = time.ticks_diff(
            time.ticks_ms(),
            cycle_start,
        )

        remaining = INTERVAL_MS - elapsed

        if remaining > 0:
            time.sleep_ms(remaining)

    elapsed_seconds = time.ticks_diff(
        time.ticks_ms(),
        test_start,
    ) / 1000

finally:
    if ble.active():
        try:
            ble.gap_scan(None)
        finally:
            ble.active(False)

gc.collect()
final_heap = gc.mem_free()

print("\n=== FINAL RESULTS ===")
print("Test duration: {:.1f} seconds".format(elapsed_seconds))
print("DHT22 successful:", successful)
print("DHT22 failed:", failed)
print("DHT22 success rate: {:.1f} %".format(
    successful / TEST_COUNT * 100
))

print("BLE packets received:", packet_count)
print("Ruuvi RAWv2 packets:", ruuvi_packet_count)

if latest_ruuvi_rssi is not None:
    print("Latest Ruuvi RSSI:", latest_ruuvi_rssi, "dBm")

print("Initial free heap:", initial_heap, "bytes")
print("Minimum free heap:", minimum_heap, "bytes")
print("Final free heap:", final_heap, "bytes")
print("Maximum observed heap reduction:", initial_heap - minimum_heap, "bytes")
print("Final observed heap reduction:", initial_heap - final_heap, "bytes")
print("BLE active:", ble.active())
print("Rendering completed: YES")
print("Physical display verification: REQUIRED")

if not activation_ok or failed > 0 or successful != TEST_COUNT or ble.active():
    result = "FAIL"
elif packet_count == 0 or ruuvi_packet_count == 0:
    result = "INCONCLUSIVE"
else:
    result = "PASS"

print("Result:", result)
print("=== TEST COMPLETE ===")
