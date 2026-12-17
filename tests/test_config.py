# SPDX-License-Identifier: MIT

"""Unit tests for the application configuration."""

import sys
import types
import unittest

from unittest.mock import patch

from src.config import (
    BLE_SCAN_DURATION_MS,
    BLE_SCAN_INTERVAL_US,
    BLE_SCAN_WINDOW_US,
    BLE_SCAN_ACTIVE,
    BLE_QUEUE_CAPACITY,
    BLE_POLL_INTERVAL_MS,
    DHT22_PIN,
    DHT22_MEASUREMENT_INTERVAL_MS,
    DHT22_MIN_INTERVAL_MS,
    DHT22_MAX_INTERVAL_MS,
    PLACEHOLDER_MAC,
    load_target_mac,
    parse_mac_address,
)

from src.config_example import RUUVI_TARGET_MAC


class TestConfig(unittest.TestCase):

    VALID_MAC = "C0:00:00:00:00:02"
    VALID_BYTES = bytes.fromhex("C00000000002")

    def test_scan_defaults(self):
        self.assertEqual(BLE_SCAN_DURATION_MS, 0)
        self.assertEqual(BLE_SCAN_INTERVAL_US, 30000)
        self.assertEqual(BLE_SCAN_WINDOW_US, 30000)
        self.assertIs(BLE_SCAN_ACTIVE, False)

    def test_scan_timing_constraints(self):
        self.assertGreater(BLE_SCAN_INTERVAL_US, 0)
        self.assertGreater(BLE_SCAN_WINDOW_US, 0)
        self.assertLessEqual(
            BLE_SCAN_WINDOW_US,
            BLE_SCAN_INTERVAL_US,
        )

    def test_queue_and_poll_defaults(self):
        self.assertEqual(BLE_QUEUE_CAPACITY, 16)
        self.assertEqual(BLE_POLL_INTERVAL_MS, 50)

    def test_dht22_pin_default(self):
        self.assertEqual(DHT22_PIN, 2)

    def test_dht22_measurement_interval_default(self):
        self.assertEqual(
            DHT22_MEASUREMENT_INTERVAL_MS,
            10000,
        )

    def test_dht22_min_interval_default(self):
        self.assertEqual(DHT22_MIN_INTERVAL_MS, 2000)

    def test_dht22_configuration_types(self):
        settings = (
            DHT22_PIN,
            DHT22_MEASUREMENT_INTERVAL_MS,
            DHT22_MIN_INTERVAL_MS,
            DHT22_MAX_INTERVAL_MS,
        )

        for value in settings:
            with self.subTest(value=value):
                self.assertIs(type(value), int)

    def test_dht22_timing_constraints(self):
        self.assertGreaterEqual(
            DHT22_MIN_INTERVAL_MS,
            2000,
        )
        self.assertGreaterEqual(
            DHT22_MEASUREMENT_INTERVAL_MS,
            DHT22_MIN_INTERVAL_MS,
        )

    def test_dht22_max_interval_default(self):
        self.assertEqual(DHT22_MAX_INTERVAL_MS, 3600000)

    def test_dht22_upper_timing_constraint(self):
        self.assertGreaterEqual(
            DHT22_MAX_INTERVAL_MS,
            DHT22_MEASUREMENT_INTERVAL_MS,
        )

    def test_valid_mac_address(self):
        result = parse_mac_address(self.VALID_MAC)

        self.assertIsInstance(result, bytes)
        self.assertEqual(len(result), 6)
        self.assertEqual(result, self.VALID_BYTES)

    def test_lowercase_mac_address(self):
        self.assertEqual(
            parse_mac_address(self.VALID_MAC.lower()),
            self.VALID_BYTES,
        )

    def test_surrounding_whitespace(self):
        self.assertEqual(
            parse_mac_address("  c0:00:00:00:00:02  "),
            self.VALID_BYTES,
        )

    def test_invalid_mac_types(self):
        for value in (None, 123, b"invalid", [], True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    parse_mac_address(value)

    def test_invalid_mac_formats(self):
        invalid_values = (
            "",
            "C0:00:00:00:00",
            "C0:00:00:00:00:02:03",
            "C0:00:00:00:00:GG",
            "C0:00:00:00:00: 2",
            "C0:00:00:00:00:+2",
            "C0-00-00-00-00-02",
        )

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_mac_address(value)

    def test_reserved_and_placeholder_addresses(self):
        invalid_values = (
            "00:00:00:00:00:00",
            "FF:FF:FF:FF:FF:FF",
            PLACEHOLDER_MAC,
        )

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_mac_address(value)

    def test_public_example_is_placeholder(self):
        self.assertEqual(
            RUUVI_TARGET_MAC,
            PLACEHOLDER_MAC,
        )

        with self.assertRaises(ValueError):
            parse_mac_address(RUUVI_TARGET_MAC)

    def test_load_valid_local_configuration(self):
        module = types.ModuleType("src.config_local")
        module.RUUVI_TARGET_MAC = self.VALID_MAC

        with patch.dict(
            sys.modules,
            {"src.config_local": module},
        ):
            self.assertEqual(
                load_target_mac(),
                self.VALID_BYTES,
            )

    def test_missing_local_configuration(self):
        with patch.dict(
            sys.modules,
            {"src.config_local": None},
        ):
            with self.assertRaises(RuntimeError):
                load_target_mac()

    def test_missing_target_setting(self):
        module = types.ModuleType("src.config_local")

        with patch.dict(
            sys.modules,
            {"src.config_local": module},
        ):
            with self.assertRaises(RuntimeError):
                load_target_mac()

    def test_invalid_local_configuration(self):
        module = types.ModuleType("src.config_local")

        for value in (
            PLACEHOLDER_MAC,
            "invalid",
            "00:00:00:00:00:00",
        ):
            module.RUUVI_TARGET_MAC = value

            with self.subTest(value=value):
                with patch.dict(
                    sys.modules,
                    {"src.config_local": module},
                ):
                    with self.assertRaises(ValueError):
                        load_target_mac()

    def test_invalid_local_configuration_type(self):
        module = types.ModuleType("src.config_local")
        module.RUUVI_TARGET_MAC = None

        with patch.dict(
            sys.modules,
            {"src.config_local": module},
        ):
            with self.assertRaises(TypeError):
                load_target_mac()




class TestValidationConfig(unittest.TestCase):

    def test_validation_defaults(self):
        from src import config

        expected = {
            "DHT22_TEMPERATURE_MIN_C": -40,
            "DHT22_TEMPERATURE_MAX_C": 80,
            "DHT22_HUMIDITY_MIN_PERCENT": 0,
            "DHT22_HUMIDITY_MAX_PERCENT": 100,
            "RUUVI_TEMPERATURE_MIN_C": -40,
            "RUUVI_TEMPERATURE_MAX_C": 85,
            "RUUVI_HUMIDITY_MIN_PERCENT": 0,
            "RUUVI_HUMIDITY_MAX_PERCENT": 100,
            "RUUVI_PRESSURE_MIN_HPA": 300,
            "RUUVI_PRESSURE_MAX_HPA": 1200,
            "RUUVI_SEQUENCE_MIN": 0,
            "RUUVI_SEQUENCE_MAX": 65534,
            "RUUVI_RSSI_MIN_DBM": -127,
            "RUUVI_RSSI_MAX_DBM": 20,
        }

        for name, value in expected.items():
            with self.subTest(setting=name):
                actual = getattr(config, name)
                self.assertIs(type(actual), int)
                self.assertEqual(actual, value)

    def test_validation_range_order(self):
        from src import config

        ranges = (
            (
                config.DHT22_TEMPERATURE_MIN_C,
                config.DHT22_TEMPERATURE_MAX_C,
            ),
            (
                config.DHT22_HUMIDITY_MIN_PERCENT,
                config.DHT22_HUMIDITY_MAX_PERCENT,
            ),
            (
                config.RUUVI_TEMPERATURE_MIN_C,
                config.RUUVI_TEMPERATURE_MAX_C,
            ),
            (
                config.RUUVI_HUMIDITY_MIN_PERCENT,
                config.RUUVI_HUMIDITY_MAX_PERCENT,
            ),
            (
                config.RUUVI_PRESSURE_MIN_HPA,
                config.RUUVI_PRESSURE_MAX_HPA,
            ),
            (
                config.RUUVI_SEQUENCE_MIN,
                config.RUUVI_SEQUENCE_MAX,
            ),
            (
                config.RUUVI_RSSI_MIN_DBM,
                config.RUUVI_RSSI_MAX_DBM,
            ),
        )

        for minimum, maximum in ranges:
            with self.subTest(minimum=minimum, maximum=maximum):
                self.assertLess(minimum, maximum)


if __name__ == "__main__":
    unittest.main()
