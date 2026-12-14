# SPDX-License-Identifier: MIT
#
# RAWv2 protocol specification and official test vectors:
# https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2
#
# The official vectors are based on:
# https://github.com/ttu/ruuvitag-sensor/tree/master/tests
#
# The balcony measurement uses an anonymized MAC address.
#
# Adapted from:
# https://github.com/i-xul/raspberry-pi-zero-weather-dashboard
# Original file: tests/test_ruuvi_decoder.py
# Original Git blob: 589abb137261e626ce1d383146160b9c8d7606a2
#
# Reused with the original project owner's permission.
# Original RAWv2 test vectors and assertions retained.

"""Unit tests for the RuuviTag RAWv2 decoder."""

import unittest

from src.ruuvi_decoder import (
    DATA_FORMAT,
    MANUFACTURER_ID,
    PAYLOAD_LENGTH,
    decode_rawv2,
)


class TestRuuviDecoder(unittest.TestCase):

    # Official Ruuvi RAWv2 test vectors.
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

    # Real balcony measurement with an anonymized MAC address.
    BALCONY_PAYLOAD = bytes.fromhex(
        "05135E2E8DC4A4FFE8FFF4FC34BF96290179C00000000001"
    )

    def test_protocol_constants(self):
        self.assertEqual(MANUFACTURER_ID, 0x0499)
        self.assertEqual(DATA_FORMAT, 5)
        self.assertEqual(PAYLOAD_LENGTH, 24)

    def test_valid_payload(self):
        result = decode_rawv2(self.VALID_PAYLOAD)

        expected = {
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
        }

        self.assertEqual(result, expected)

    def test_maximum_values(self):
        result = decode_rawv2(self.MAXIMUM_PAYLOAD)

        expected = {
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
        }

        self.assertEqual(result, expected)

    def test_minimum_values(self):
        result = decode_rawv2(self.MINIMUM_PAYLOAD)

        expected = {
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
        }

        self.assertEqual(result, expected)

    def test_unavailable_values(self):
        result = decode_rawv2(self.INVALID_PAYLOAD)

        self.assertEqual(result["data_format"], 5)
        self.assertEqual(len(result), 12)

        for field, value in result.items():
            if field != "data_format":
                with self.subTest(field=field):
                    self.assertIsNone(value)

    def test_real_balcony_measurement(self):
        result = decode_rawv2(self.BALCONY_PAYLOAD)

        expected = {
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
        }

        self.assertEqual(result, expected)

    def test_negative_temperature(self):
        payload = bytearray(self.VALID_PAYLOAD)
        payload[1:3] = (-2000).to_bytes(
            2, byteorder="big", signed=True
        )

        result = decode_rawv2(bytes(payload))

        self.assertEqual(result["temperature"], -10.0)

    def test_unavailable_temperature_only(self):
        payload = bytearray(self.VALID_PAYLOAD)
        payload[1:3] = bytes.fromhex("8000")

        result = decode_rawv2(bytes(payload))

        self.assertIsNone(result["temperature"])
        self.assertEqual(result["humidity"], 53.49)
        self.assertEqual(result["pressure"], 1000.44)

    def test_unavailable_battery_only(self):
        payload = bytearray(self.VALID_PAYLOAD)
        power = (2047 << 5) | 22
        payload[13:15] = power.to_bytes(2, byteorder="big")

        result = decode_rawv2(bytes(payload))

        self.assertIsNone(result["battery_voltage_mv"])
        self.assertEqual(result["tx_power_dbm"], 4)

    def test_unavailable_tx_power_only(self):
        payload = bytearray(self.VALID_PAYLOAD)
        power = (1377 << 5) | 31
        payload[13:15] = power.to_bytes(2, byteorder="big")

        result = decode_rawv2(bytes(payload))

        self.assertEqual(result["battery_voltage_mv"], 2977)
        self.assertIsNone(result["tx_power_dbm"])

    def test_empty_payload(self):
        with self.assertRaises(ValueError):
            decode_rawv2(b"")

    def test_short_payload(self):
        with self.assertRaises(ValueError):
            decode_rawv2(self.VALID_PAYLOAD[:-1])

    def test_long_payload(self):
        with self.assertRaises(ValueError):
            decode_rawv2(self.VALID_PAYLOAD + b"\x00")

    def test_unsupported_data_format(self):
        payload = bytes([3]) + self.VALID_PAYLOAD[1:]

        with self.assertRaises(ValueError):
            decode_rawv2(payload)

    def test_invalid_payload_types(self):
        invalid_payloads = (
            None,
            123,
            "0512FC",
            [5, 18, 252],
            bytearray(self.VALID_PAYLOAD),
        )

        for payload in invalid_payloads:
            with self.subTest(payload=payload):
                with self.assertRaises(TypeError):
                    decode_rawv2(payload)


if __name__ == "__main__":
    unittest.main()
