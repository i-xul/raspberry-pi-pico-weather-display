"""Validate Bluetooth Low Energy initialization and passive scanning."""

import bluetooth
import gc
import time

IRQ_SCAN_RESULT = 5
IRQ_SCAN_DONE = 6

SCAN_DURATION_MS = 10000
SCAN_INTERVAL_US = 30000
SCAN_WINDOW_US = 30000

packet_count = 0
scan_completed = False

minimum_rssi = None
maximum_rssi = None


def irq_handler(event, data):
    global packet_count
    global scan_completed
    global minimum_rssi
    global maximum_rssi

    if event == IRQ_SCAN_RESULT:
        addr_type, addr, adv_type, rssi, adv_data = data

        packet_count += 1

        if minimum_rssi is None or rssi < minimum_rssi:
            minimum_rssi = rssi

        if maximum_rssi is None or rssi > maximum_rssi:
            maximum_rssi = rssi

    elif event == IRQ_SCAN_DONE:
        scan_completed = True


print("=== BLUETOOTH LE TEST ===")

gc.collect()
initial_heap = gc.mem_free()

print("Initial free heap:", initial_heap, "bytes")

ble = bluetooth.BLE()

try:
    ble.active(True)
    ble.irq(irq_handler)

    activation_ok = ble.active()

    print("BLE active:", activation_ok)

    gc.collect()
    active_heap = gc.mem_free()

    print("Free heap with BLE active:", active_heap, "bytes")

    print("\n=== PASSIVE SCAN ===")
    print("Duration:", SCAN_DURATION_MS, "ms")
    print("Interval:", SCAN_INTERVAL_US, "us")
    print("Window:", SCAN_WINDOW_US, "us")

    ble.gap_scan(
        SCAN_DURATION_MS,
        SCAN_INTERVAL_US,
        SCAN_WINDOW_US,
        False,
    )

    start = time.ticks_ms()

    while not scan_completed:
        if time.ticks_diff(time.ticks_ms(), start) >= SCAN_DURATION_MS + 2000:
            break

        time.sleep_ms(100)

finally:
    if ble.active():
        try:
            ble.gap_scan(None)
        finally:
            ble.active(False)

gc.collect()
final_heap = gc.mem_free()

print("\n=== FINAL RESULTS ===")
print("BLE activation:", "PASS" if activation_ok else "FAIL")
print("Scan completion:", "PASS" if scan_completed else "FAIL")
print("BLE packets received:", packet_count)

if packet_count > 0:
    print("Minimum RSSI:", minimum_rssi, "dBm")
    print("Maximum RSSI:", maximum_rssi, "dBm")

print("Initial free heap:", initial_heap, "bytes")
print("Active free heap:", active_heap, "bytes")
print("Final free heap:", final_heap, "bytes")
print("Observed heap reduction:", initial_heap - final_heap, "bytes")
print("BLE active:", ble.active())

if not activation_ok or not scan_completed or ble.active():
    result = "FAIL"
elif packet_count == 0:
    result = "INCONCLUSIVE"
else:
    result = "PASS"

print("Result:", result)
print("=== TEST COMPLETE ===")
