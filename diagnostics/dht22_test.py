"""Validate the external DHT22 temperature and humidity sensor."""

import gc
import time
import machine
import dht

DHT_PIN = 2
TEST_COUNT = 10
INTERVAL_SECONDS = 5
STARTUP_DELAY_SECONDS = 3

print("=== DHT22 SENSOR TEST ===")

sensor = dht.DHT22(machine.Pin(DHT_PIN))

successful = 0
failed = 0

temperature_min = None
temperature_max = None
humidity_min = None
humidity_max = None

gc.collect()
initial_heap = gc.mem_free()
minimum_heap = initial_heap

print("GPIO:", DHT_PIN)
print("Test count:", TEST_COUNT)
print("Measurement interval:", INTERVAL_SECONDS, "seconds")
print("Initial free heap:", initial_heap, "bytes")

time.sleep(STARTUP_DELAY_SECONDS)

print("\n=== MEASUREMENTS ===")

for index in range(1, TEST_COUNT + 1):
    try:
        sensor.measure()

        temperature = sensor.temperature()
        humidity = sensor.humidity()

        if not (-40 <= temperature <= 80):
            raise ValueError("Temperature outside sensor range")

        if not (0 <= humidity <= 100):
            raise ValueError("Humidity outside sensor range")

        successful += 1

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

        print(
            "Test {}/{} | ERROR: {}".format(
                index,
                TEST_COUNT,
                error,
            )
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
    print("Temperature minimum:", temperature_min, "C")
    print("Temperature maximum:", temperature_max, "C")
    print("Humidity minimum:", humidity_min, "% RH")
    print("Humidity maximum:", humidity_max, "% RH")

print("Initial free heap:", initial_heap, "bytes")
print("Minimum free heap:", minimum_heap, "bytes")
print("Final free heap:", final_heap, "bytes")
print("Observed heap reduction:", initial_heap - final_heap, "bytes")

print("Result:", "PASS" if successful == TEST_COUNT else "FAIL")
print("=== TEST COMPLETE ===")
