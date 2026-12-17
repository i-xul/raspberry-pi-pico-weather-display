# SPDX-License-Identifier: MIT

"""Unit tests for sensor measurement validation."""

import unittest

from src.validation import (
    validate_dht22,
    validate_ruuvi,
)
from src.ruuvi_decoder import decode_rawv2


DHT22 = {
    "temperature": 23.5,
    "humidity": 42.0,
    "received_ms": 2000,
}

RUUVI = {
    "data_format": 5,
    "temperature": 24.3,
    "humidity": 53.49,
    "pressure": 1000.44,
    "measurement_sequence": 205,
    "rssi": -58,
    "received_ms": 2000,
}

INVALID_NUMBERS = (
    None,
    True,
    False,
    "23.5",
    b"23.5",
    [],
    {},
    (),
    complex(1, 0),
    float("nan"),
    float("inf"),
    float("-inf"),
)

INVALID_INTEGERS = INVALID_NUMBERS + (
    0.0,
    1.5,
    -1.5,
)


class ValidationTestCase(unittest.TestCase):

    def check_values(
        self, validator, base, field, values, expected
    ):
        for value in values:
            with self.subTest(field=field, value=value):
                measurement = dict(base)
                measurement[field] = value

                self.assertEqual(
                    validator(measurement),
                    expected,
                )

    def check_missing(self, validator, base, fields):
        for field, reason in fields:
            with self.subTest(field=field):
                measurement = dict(base)
                del measurement[field]

                self.assertEqual(
                    validator(measurement),
                    (False, reason),
                )


class TestDHT22Validation(ValidationTestCase):

    def test_normal_measurement(self):
        self.assertEqual(
            validate_dht22(DHT22),
            (True, None),
        )

    def test_invalid_container(self):
        for value in (None, [], (), 123, True, "data"):
            with self.subTest(value=value):
                self.assertEqual(
                    validate_dht22(value),
                    (False, "invalid_measurement"),
                )

    def test_empty_measurement(self):
        self.assertEqual(
            validate_dht22({}),
            (False, "invalid_temperature"),
        )

    def test_missing_fields(self):
        self.check_missing(
            validate_dht22,
            DHT22,
            (
                ("temperature", "invalid_temperature"),
                ("humidity", "invalid_humidity"),
                ("received_ms", "invalid_timestamp"),
            ),
        )

    def test_temperature_boundaries(self):
        self.check_values(
            validate_dht22, DHT22, "temperature",
            (-40, -40.0, -39.9, 0, 79.9, 80, 80.0),
            (True, None),
        )

    def test_temperature_out_of_range(self):
        self.check_values(
            validate_dht22, DHT22, "temperature",
            (-1000, -40.1, 80.1, 1000),
            (False, "invalid_temperature"),
        )

    def test_temperature_invalid_types(self):
        self.check_values(
            validate_dht22, DHT22, "temperature",
            INVALID_NUMBERS,
            (False, "invalid_temperature"),
        )

    def test_humidity_boundaries(self):
        self.check_values(
            validate_dht22, DHT22, "humidity",
            (0, 0.0, 0.1, 50, 99.9, 100, 100.0),
            (True, None),
        )

    def test_humidity_out_of_range(self):
        self.check_values(
            validate_dht22, DHT22, "humidity",
            (-100, -0.1, 100.1, 1000),
            (False, "invalid_humidity"),
        )

    def test_humidity_invalid_types(self):
        self.check_values(
            validate_dht22, DHT22, "humidity",
            INVALID_NUMBERS,
            (False, "invalid_humidity"),
        )

    def test_valid_timestamps(self):
        self.check_values(
            validate_dht22, DHT22, "received_ms",
            (0, 1, 2000, (1 << 30) - 1),
            (True, None),
        )

    def test_invalid_timestamps(self):
        self.check_values(
            validate_dht22, DHT22, "received_ms",
            INVALID_INTEGERS + (-1, -1000),
            (False, "invalid_timestamp"),
        )

    def test_input_unchanged(self):
        measurement = dict(DHT22)
        before = dict(measurement)

        validate_dht22(measurement)

        self.assertEqual(measurement, before)

    def test_invalid_input_unchanged(self):
        measurement = dict(DHT22, temperature=999)
        before = dict(measurement)

        validate_dht22(measurement)

        self.assertEqual(measurement, before)

    def test_additional_fields(self):
        measurement = dict(DHT22, extra=None)

        self.assertEqual(
            validate_dht22(measurement),
            (True, None),
        )

    def test_zero_measurements(self):
        self.assertEqual(
            validate_dht22({
                "temperature": 0,
                "humidity": 0,
                "received_ms": 0,
            }),
            (True, None),
        )


class TestRuuviValidation(ValidationTestCase):

    def test_normal_measurement(self):
        self.assertEqual(
            validate_ruuvi(RUUVI),
            (True, None),
        )

    def test_invalid_container(self):
        for value in (None, [], (), 123, True, "data"):
            with self.subTest(value=value):
                self.assertEqual(
                    validate_ruuvi(value),
                    (False, "invalid_measurement"),
                )

    def test_empty_measurement(self):
        self.assertEqual(
            validate_ruuvi({}),
            (False, "invalid_data_format"),
        )

    def test_missing_fields(self):
        self.check_missing(
            validate_ruuvi,
            RUUVI,
            (
                ("data_format", "invalid_data_format"),
                ("temperature", "invalid_temperature"),
                ("humidity", "invalid_humidity"),
                ("pressure", "invalid_pressure"),
                ("measurement_sequence", "invalid_sequence"),
                ("rssi", "invalid_rssi"),
                ("received_ms", "invalid_timestamp"),
            ),
        )

    def test_invalid_data_format(self):
        self.check_values(
            validate_ruuvi, RUUVI, "data_format",
            INVALID_INTEGERS + (-1, 0, 3, 4, 6, 255, 5.0),
            (False, "invalid_data_format"),
        )

    def test_temperature_boundaries(self):
        self.check_values(
            validate_ruuvi, RUUVI, "temperature",
            (-40, -39.9, 0, 84.9, 85, 85.0),
            (True, None),
        )

    def test_temperature_out_of_range(self):
        self.check_values(
            validate_ruuvi, RUUVI, "temperature",
            (-1000, -40.1, 85.1, 1000),
            (False, "invalid_temperature"),
        )

    def test_temperature_invalid_types(self):
        self.check_values(
            validate_ruuvi, RUUVI, "temperature",
            INVALID_NUMBERS,
            (False, "invalid_temperature"),
        )

    def test_humidity_boundaries(self):
        self.check_values(
            validate_ruuvi, RUUVI, "humidity",
            (0, 0.0, 0.1, 50, 99.9, 100, 100.0),
            (True, None),
        )

    def test_humidity_out_of_range(self):
        self.check_values(
            validate_ruuvi, RUUVI, "humidity",
            (-100, -0.1, 100.1, 1000),
            (False, "invalid_humidity"),
        )

    def test_humidity_invalid_types(self):
        self.check_values(
            validate_ruuvi, RUUVI, "humidity",
            INVALID_NUMBERS,
            (False, "invalid_humidity"),
        )

    def test_pressure_boundaries(self):
        self.check_values(
            validate_ruuvi, RUUVI, "pressure",
            (300, 300.0, 300.1, 1013.25, 1199.9, 1200),
            (True, None),
        )

    def test_pressure_out_of_range(self):
        self.check_values(
            validate_ruuvi, RUUVI, "pressure",
            (-1, 0, 299.9, 1200.1, 2000),
            (False, "invalid_pressure"),
        )

    def test_pressure_invalid_types(self):
        self.check_values(
            validate_ruuvi, RUUVI, "pressure",
            INVALID_NUMBERS,
            (False, "invalid_pressure"),
        )

    def test_sequence_boundaries(self):
        self.check_values(
            validate_ruuvi, RUUVI, "measurement_sequence",
            (0, 1, 32768, 65533, 65534),
            (True, None),
        )

    def test_sequence_out_of_range(self):
        self.check_values(
            validate_ruuvi, RUUVI, "measurement_sequence",
            (-1, 65535, 65536, 100000),
            (False, "invalid_sequence"),
        )

    def test_sequence_invalid_types(self):
        self.check_values(
            validate_ruuvi, RUUVI, "measurement_sequence",
            INVALID_INTEGERS,
            (False, "invalid_sequence"),
        )

    def test_rssi_boundaries(self):
        self.check_values(
            validate_ruuvi, RUUVI, "rssi",
            (-127, -126, -58, -1, 0, 19, 20),
            (True, None),
        )

    def test_rssi_out_of_range(self):
        self.check_values(
            validate_ruuvi, RUUVI, "rssi",
            (-128, -1000, 21, 127),
            (False, "invalid_rssi"),
        )

    def test_rssi_invalid_types(self):
        self.check_values(
            validate_ruuvi, RUUVI, "rssi",
            INVALID_INTEGERS,
            (False, "invalid_rssi"),
        )

    def test_valid_timestamps(self):
        self.check_values(
            validate_ruuvi, RUUVI, "received_ms",
            (0, 1, 2000, (1 << 30) - 1),
            (True, None),
        )

    def test_invalid_timestamps(self):
        self.check_values(
            validate_ruuvi, RUUVI, "received_ms",
            INVALID_INTEGERS + (-1, -1000),
            (False, "invalid_timestamp"),
        )

    def test_input_unchanged(self):
        measurement = dict(RUUVI)
        before = dict(measurement)

        validate_ruuvi(measurement)

        self.assertEqual(measurement, before)

    def test_invalid_input_unchanged(self):
        measurement = dict(RUUVI, pressure=9999)
        before = dict(measurement)

        validate_ruuvi(measurement)

        self.assertEqual(measurement, before)

    def test_optional_fields_unavailable(self):
        measurement = dict(
            RUUVI,
            acceleration_x_mg=None,
            acceleration_y_mg=None,
            acceleration_z_mg=None,
            battery_voltage_mv=None,
            tx_power_dbm=None,
            movement_counter=None,
            mac_address=None,
        )

        self.assertEqual(
            validate_ruuvi(measurement),
            (True, None),
        )

    def test_additional_fields(self):
        self.assertEqual(
            validate_ruuvi(dict(RUUVI, extra=None)),
            (True, None),
        )

    def test_zero_measurements(self):
        measurement = dict(
            RUUVI,
            temperature=0,
            humidity=0,
            measurement_sequence=0,
            received_ms=0,
        )

        self.assertEqual(
            validate_ruuvi(measurement),
            (True, None),
        )


class TestValidationIntegration(unittest.TestCase):

    def test_official_rawv2_vector(self):
        payload = bytes.fromhex(
            "0512FC5394C37C0004FFFC040CAC364200CDCBB8334C884F"
        )

        measurement = decode_rawv2(payload)
        measurement["rssi"] = -58
        measurement["received_ms"] = 2000

        self.assertEqual(
            validate_ruuvi(measurement),
            (True, None),
        )

    def test_unavailable_decoded_temperature(self):
        payload = bytearray.fromhex(
            "0512FC5394C37C0004FFFC040CAC364200CDCBB8334C884F"
        )

        payload[1:3] = bytes.fromhex("8000")

        measurement = decode_rawv2(bytes(payload))
        measurement["rssi"] = -58
        measurement["received_ms"] = 2000

        self.assertIsNone(measurement["temperature"])

        self.assertEqual(
            validate_ruuvi(measurement),
            (False, "invalid_temperature"),
        )

    def test_unavailable_decoded_humidity(self):
        payload = bytearray.fromhex(
            "0512FC5394C37C0004FFFC040CAC364200CDCBB8334C884F"
        )

        payload[3:5] = bytes.fromhex("FFFF")

        measurement = decode_rawv2(bytes(payload))
        measurement["rssi"] = -58
        measurement["received_ms"] = 2000

        self.assertIsNone(measurement["humidity"])

        self.assertEqual(
            validate_ruuvi(measurement),
            (False, "invalid_humidity"),
        )

    def test_unavailable_decoded_pressure(self):
        payload = bytearray.fromhex(
            "0512FC5394C37C0004FFFC040CAC364200CDCBB8334C884F"
        )

        payload[5:7] = bytes.fromhex("FFFF")

        measurement = decode_rawv2(bytes(payload))
        measurement["rssi"] = -58
        measurement["received_ms"] = 2000

        self.assertIsNone(measurement["pressure"])

        self.assertEqual(
            validate_ruuvi(measurement),
            (False, "invalid_pressure"),
        )

    def test_sensor_specific_temperature_limits(self):
        self.assertEqual(
            validate_dht22(dict(DHT22, temperature=85)),
            (False, "invalid_temperature"),
        )

        self.assertEqual(
            validate_ruuvi(dict(RUUVI, temperature=85)),
            (True, None),
        )

    def test_independent_sensor_validation(self):
        self.assertEqual(
            validate_dht22(dict(DHT22, humidity=999)),
            (False, "invalid_humidity"),
        )

        self.assertEqual(
            validate_ruuvi(RUUVI),
            (True, None),
        )

    def test_repeated_validation(self):
        for _ in range(1000):
            self.assertEqual(
                validate_dht22(DHT22),
                (True, None),
            )

            self.assertEqual(
                validate_ruuvi(RUUVI),
                (True, None),
            )

    def test_validation_does_not_track_freshness(self):
        for timestamp in ((1 << 30) - 1, 0, 1):
            self.assertEqual(
                validate_dht22(
                    dict(DHT22, received_ms=timestamp)
                ),
                (True, None),
            )

            self.assertEqual(
                validate_ruuvi(
                    dict(RUUVI, received_ms=timestamp)
                ),
                (True, None),
            )


if __name__ == "__main__":
    unittest.main()
