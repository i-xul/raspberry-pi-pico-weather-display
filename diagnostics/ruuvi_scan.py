"""Detect Ruuvi RAWv2 advertisements using passive BLE scanning."""

import bluetooth
import gc
import time

IRQ_SCAN_RESULT = 5
IRQ_SCAN_DONE = 6

MANUFACTURER_TYPE = 0xFF
RUUVI_MANUFACTURER_ID = 0x0499
RUUVI_DATA_FORMAT = 5
RUUVI_PAYLOAD_LENGTH = 24

SCAN_DURATION_MS = 30000
SCAN_INTERVAL_US = 30000
SCAN_WINDOW_US = 30000

packet_count = 0
ruuvi_packet_count = 0
scan_completed = False

minimum_rssi = None
maximum_rssi = None
latest_rssi = None
latest_payload = None


def irq_handler(event, data):
    global packet_count
    global ruuvi_packet_count
    global scan_completed
    global minimum_rssi
    global maximum_rssi
    global latest_rssi
    global latest_payload

    if event == IRQ_SCAN_DONE:
        scan_completed = True
        return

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

        ad_type = adv_data[index + 1]

        if ad_type == MANUFACTURER_TYPE and length == 27:
            manufacturer_id = (
                adv_data[index + 2]
                | (adv_data[index + 3] << 8)
            )

            if manufacturer_id == RUUVI_MANUFACTURER_ID:
                payload = adv_data[index + 4:end]

                if (
                    len(payload) == RUUVI_PAYLOAD_LENGTH
                    and payload[0] == RUUVI_DATA_FORMAT
                ):
                    ruuvi_packet_count += 1

                    latest_payload = bytes(payload)
                    latest_rssi = rssi

                    if minimum_rssi is None or rssi < minimum_rssi:
                        minimum_rssi = rssi

                    if maximum_rssi is None or rssi > maximum_rssi:
                        maximum_rssi = rssi

                    return

        index = end


print("=== RUUVI RAWv2 SCAN TEST ===")

gc.collect()
initial_heap = gc.mem_free()

print("Initial free heap:", initial_heap, "bytes")
print("Manufacturer ID: 0x{:04X}".format(RUUVI_MANUFACTURER_ID))
print("Expected data format:", RUUVI_DATA_FORMAT)
print("Expected payload length:", RUUVI_PAYLOAD_LENGTH)

ble = bluetooth.BLE()

try:
    ble.active(True)
    ble.irq(irq_handler)

    activation_ok = ble.active()

    print("BLE active:", activation_ok)

    print("\n=== PASSIVE SCAN ===")
    print("Duration:", SCAN_DURATION_MS, "ms")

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
print("Total BLE packets:", packet_count)
print("Ruuvi RAWv2 packets:", ruuvi_packet_count)

if latest_payload is not None:
    print("Latest payload length:", len(latest_payload), "bytes")
    print("Latest data format:", latest_payload[0])
    print("Latest Ruuvi RSSI:", latest_rssi, "dBm")
    print("Minimum Ruuvi RSSI:", minimum_rssi, "dBm")
    print("Maximum Ruuvi RSSI:", maximum_rssi, "dBm")

print("Initial free heap:", initial_heap, "bytes")
print("Final free heap:", final_heap, "bytes")
print("Observed heap reduction:", initial_heap - final_heap, "bytes")
print("BLE active:", ble.active())

if not activation_ok or not scan_completed or ble.active():
    result = "FAIL"
elif ruuvi_packet_count == 0:
    result = "INCONCLUSIVE"
else:
    result = "PASS"

print("Result:", result)
print("=== TEST COMPLETE ===")
