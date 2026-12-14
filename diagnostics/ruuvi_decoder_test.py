# SPDX-License-Identifier: MIT
#
# RAWv2 protocol specification and official test vectors:
# https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2
#
# The official vectors are based on:
# https://github.com/ttu/ruuvitag-sensor/tree/master/tests
#
# The balcony measurement uses an anonymized MAC address.
"""Validate the RAWv2 decoder on MicroPython."""

import gc
import time

gc.collect()
heap_before_import = gc.mem_free()

from ruuvi_decoder import (
    DATA_FORMAT,
    MANUFACTURER_ID,
    PAYLOAD_LENGTH,
    decode_rawv2,
)

gc.collect()
heap_after_import = gc.mem_free()

VALID_PAYLOAD = bytes.fromhex(
    "0512FC5394C37C0004FFFC040CAC364200CDCBB8334C884F"
)

MAXIMUM_PAYLOAD = bytes.fromhex(
    "057FFFFFFEFFFE7FFF7FFF7FFFFFDEFEFFFECBB8334C884F"
)

MINIMUM_PAYLOAD = bytes.fromhex(
    "058001000000008001800180010000000000CBB8334C884F"
)

INVALID_PAYLOAD = bytes.fromhex(
    "058000FFFFFFFF800080008000FFFFFFFFFFFFFFFFFFFFFF"
)

BALCONY_PAYLOAD = bytes.fromhex(
    "05135E2E8DC4A4FFE8FFF4FC34BF96290179C00000000001"
)

FLOAT_TOLERANCE = 0.00005
REPEAT_COUNT = 1000

passed = 0
failed = 0


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def check_value(actual, expected, field):
    if isinstance(expected, float):
        check(
            isinstance(actual, float)
            and abs(actual - expected) <= FLOAT_TOLERANCE,
            "{}: expected {}, got {}".format(
                field, expected, actual
            ),
        )
    else:
        check(
            actual == expected,
            "{}: expected {}, got {}".format(
                field, expected, actual
            ),
        )


def check_fields(result, expected):
    for field in expected:
        check(field in result, "Missing field: " + field)
        check_value(result[field], expected[field], field)


def check_result(payload, expected):
    result = decode_rawv2(payload)
    check(len(result) == len(expected), "Field count mismatch")
    check_fields(result, expected)


def expect_exception(exception_type, payload):
    try:
        decode_rawv2(payload)
    except exception_type:
        return

    raise AssertionError("Expected exception was not raised")


def run_test(name, function):
    global passed, failed

    try:
        function()
        passed += 1
        print("[PASS]", name)
    except Exception as error:
        failed += 1
        print("[FAIL]", name, repr(error))


def test_protocol_constants():
    check(MANUFACTURER_ID == 0x0499, "Manufacturer ID")
    check(DATA_FORMAT == 5, "Data format")
    check(PAYLOAD_LENGTH == 24, "Payload length")


def test_valid_payload():
    check_result(VALID_PAYLOAD, {
        "data_format": 5,
        "temperature": 24.3,
        "humidity": 53.49,
        "pressure": 1000.44,
        "acceleration_x_mg": 4,
        "acceleration_y_mg": -4,
        "acceleration_z_mg": 1036,
        "battery_voltage_mv": 2977,
        "tx_power_dbm": 4,
        "movement_counter": 66,
        "measurement_sequence": 205,
        "mac_address": "CB:B8:33:4C:88:4F",
    })


def test_maximum_values():
    check_result(MAXIMUM_PAYLOAD, {
        "data_format": 5,
        "temperature": 163.835,
        "humidity": 163.835,
        "pressure": 1155.34,
        "acceleration_x_mg": 32767,
        "acceleration_y_mg": 32767,
        "acceleration_z_mg": 32767,
        "battery_voltage_mv": 3646,
        "tx_power_dbm": 20,
        "movement_counter": 254,
        "measurement_sequence": 65534,
        "mac_address": "CB:B8:33:4C:88:4F",
    })


def test_minimum_values():
    check_result(MINIMUM_PAYLOAD, {
        "data_format": 5,
        "temperature": -163.835,
        "humidity": 0.0,
        "pressure": 500.0,
        "acceleration_x_mg": -32767,
        "acceleration_y_mg": -32767,
        "acceleration_z_mg": -32767,
        "battery_voltage_mv": 1600,
        "tx_power_dbm": -40,
        "movement_counter": 0,
        "measurement_sequence": 0,
        "mac_address": "CB:B8:33:4C:88:4F",
    })


def test_unavailable_values():
    result = decode_rawv2(INVALID_PAYLOAD)

    check(len(result) == 12, "Field count")
    check(result["data_format"] == 5, "Data format")

    for field in result:
        if field != "data_format":
            check(result[field] is None, field)


def test_real_balcony_measurement():
    check_result(BALCONY_PAYLOAD, {
        "data_format": 5,
        "temperature": 24.79,
        "humidity": 29.7925,
        "pressure": 1003.4,
        "acceleration_x_mg": -24,
        "acceleration_y_mg": -12,
        "acceleration_z_mg": -972,
        "battery_voltage_mv": 3132,
        "tx_power_dbm": 4,
        "movement_counter": 41,
        "measurement_sequence": 377,
        "mac_address": "C0:00:00:00:00:01",
    })


def test_negative_temperature():
    payload = bytearray(VALID_PAYLOAD)
    payload[1:3] = bytes.fromhex("F830")
    result = decode_rawv2(bytes(payload))
    check_value(result["temperature"], -10.0, "temperature")


def test_unavailable_temperature_only():
    payload = bytearray(VALID_PAYLOAD)
    payload[1:3] = bytes.fromhex("8000")

    check_fields(decode_rawv2(bytes(payload)), {
        "temperature": None,
        "humidity": 53.49,
        "pressure": 1000.44,
    })


def test_unavailable_battery_only():
    payload = bytearray(VALID_PAYLOAD)
    payload[13:15] = bytes.fromhex("FFF6")

    check_fields(decode_rawv2(bytes(payload)), {
        "battery_voltage_mv": None,
        "tx_power_dbm": 4,
    })


def test_unavailable_tx_power_only():
    payload = bytearray(VALID_PAYLOAD)
    payload[13:15] = bytes.fromhex("AC3F")

    check_fields(decode_rawv2(bytes(payload)), {
        "battery_voltage_mv": 2977,
        "tx_power_dbm": None,
    })


def test_empty_payload():
    expect_exception(ValueError, b"")


def test_short_payload():
    expect_exception(ValueError, VALID_PAYLOAD[:-1])


def test_long_payload():
    expect_exception(ValueError, VALID_PAYLOAD + b"\x00")


def test_unsupported_data_format():
    expect_exception(ValueError, b"\x03" + VALID_PAYLOAD[1:])


def test_invalid_payload_types():
    for payload in (
        None,
        123,
        "0512FC",
        [5, 18, 252],
        bytearray(VALID_PAYLOAD),
    ):
        expect_exception(TypeError, payload)


def main():
    print("=== RUUVI RAWV2 DECODER TEST ===")
    print("Heap before import:", heap_before_import)
    print("Heap after import:", heap_after_import)
    print("Import heap difference:",
          heap_before_import - heap_after_import)
    print("Float tolerance:", FLOAT_TOLERANCE)

    print("\n=== FUNCTIONAL TESTS ===")

    tests = (
        test_protocol_constants,
        test_valid_payload,
        test_maximum_values,
        test_minimum_values,
        test_unavailable_values,
        test_real_balcony_measurement,
        test_negative_temperature,
        test_unavailable_temperature_only,
        test_unavailable_battery_only,
        test_unavailable_tx_power_only,
        test_empty_payload,
        test_short_payload,
        test_long_payload,
        test_unsupported_data_format,
        test_invalid_payload_types,
    )

    for function in tests:
        run_test(function.__name__, function)

    print("\n=== FUNCTIONAL TEST RESULTS ===")
    print("Passed:", passed)
    print("Failed:", failed)
    print("Total:", len(tests))

    if failed:
        raise RuntimeError("Functional tests failed")

    print("\n=== REPEATED DECODING TEST ===")

    gc.collect()
    initial_heap = gc.mem_free()
    minimum_heap = initial_heap

    start = time.ticks_ms()

    for index in range(1, REPEAT_COUNT + 1):
        result = decode_rawv2(VALID_PAYLOAD)

        check_value(
            result["temperature"], 24.3, "temperature"
        )
        check(
            result["measurement_sequence"] == 205,
            "Measurement sequence",
        )

        del result

        if index % 100 == 0:
            gc.collect()
            free_heap = gc.mem_free()
            minimum_heap = min(minimum_heap, free_heap)

            print(
                "Iteration:", index,
                "| Free heap:", free_heap,
            )

    elapsed = time.ticks_diff(time.ticks_ms(), start)

    gc.collect()
    final_heap = gc.mem_free()

    print("\n=== FINAL RESULTS ===")
    print("Functional tests:", passed, "/", len(tests))
    print("Repeated decodes:", REPEAT_COUNT)
    print("Elapsed time:", elapsed, "ms")
    print("Initial free heap:", initial_heap)
    print("Minimum sampled free heap:", minimum_heap)
    print("Final free heap:", final_heap)
    print("Maximum sampled heap reduction:",
          initial_heap - minimum_heap)
    print("Final heap reduction:", initial_heap - final_heap)
    print("Result: PASS")
    print("=== TEST COMPLETE ===")


if __name__ == "__main__":
    main()
