# SPDX-License-Identifier: MIT

"""Unit tests for scheduled DHT22 sensor measurements."""

import sys
import types
import unittest

from unittest.mock import Mock, patch

from src.config import (
    DHT22_PIN,
    DHT22_MEASUREMENT_INTERVAL_MS,
    DHT22_MIN_INTERVAL_MS,
    DHT22_MAX_INTERVAL_MS,
)

from src.dht22_sensor import DHT22Sensor


TICKS_PERIOD = 1 << 30
TICKS_HALF_PERIOD = TICKS_PERIOD // 2


class FakeClock:
    """Simulate MicroPython's wrapping millisecond clock."""

    def __init__(self, now=0):
        self.now = now % TICKS_PERIOD

    def __call__(self):
        return self.now

    def advance(self, milliseconds):
        self.now = (self.now + milliseconds) % TICKS_PERIOD

    @staticmethod
    def ticks_diff(new, old):
        return (
            (new - old + TICKS_HALF_PERIOD) % TICKS_PERIOD
        ) - TICKS_HALF_PERIOD


class FakeDHT22:
    """Simulate sensor readings, timing and communication errors."""

    def __init__(self, clock):
        self.clock = clock
        self.temperature_value = 23.5
        self.humidity_value = 42.0
        self.duration_ms = 0

        self.measure_calls = 0
        self.temperature_calls = 0
        self.humidity_calls = 0

        self.measure_error = None
        self.temperature_error = None
        self.humidity_error = None

    def measure(self):
        self.measure_calls += 1
        self.clock.advance(self.duration_ms)

        if self.measure_error is not None:
            raise self.measure_error

    def temperature(self):
        self.temperature_calls += 1

        if self.temperature_error is not None:
            raise self.temperature_error

        return self.temperature_value

    def humidity(self):
        self.humidity_calls += 1

        if self.humidity_error is not None:
            raise self.humidity_error

        return self.humidity_value


class ChecksumErrorSubclass(Exception):
    """Unexpected exception with a checksum-like message."""


class DHT22TestCase(unittest.TestCase):
    """Shared fixtures and assertions for DHT22 tests."""

    def setUp(self):
        self.clock = FakeClock()
        self.hardware = FakeDHT22(self.clock)
        self.sensor = self.create_sensor()

    def create_sensor(self, **overrides):
        arguments = {
            "sensor": self.hardware,
            "clock": self.clock,
            "ticks_diff": self.clock.ticks_diff,
        }

        arguments.update(overrides)

        return DHT22Sensor(**arguments)

    def first_measurement(self):
        self.clock.advance(DHT22_MIN_INTERVAL_MS)
        return self.sensor.poll()

    def next_measurement(self):
        self.clock.advance(DHT22_MEASUREMENT_INTERVAL_MS)
        return self.sensor.poll()

    def assert_measurement(
        self,
        result,
        timestamp,
        temperature=23.5,
        humidity=42.0,
    ):
        self.assertEqual(
            result,
            {
                "temperature": temperature,
                "humidity": humidity,
                "received_ms": timestamp,
            },
        )

    def assert_stats(
        self,
        attempts=0,
        successes=0,
        errors=0,
        consecutive=0,
        last_attempt=None,
        last_success=None,
        sensor=None,
    ):
        if sensor is None:
            sensor = self.sensor

        self.assertEqual(
            sensor.get_stats(),
            {
                "measurement_attempts": attempts,
                "successful_measurements": successes,
                "measurement_errors": errors,
                "consecutive_errors": consecutive,
                "last_attempt_ms": last_attempt,
                "last_success_ms": last_success,
            },
        )

    def assert_handled_error(self, stage, error):
        setattr(self.hardware, stage + "_error", error)

        self.assertIsNone(self.first_measurement())

        self.assert_stats(
            attempts=1,
            errors=1,
            consecutive=1,
            last_attempt=2000,
        )

        expected_calls = {
            "measure": (1, 0, 0),
            "temperature": (1, 1, 0),
            "humidity": (1, 1, 1),
        }

        self.assertEqual(
            (
                self.hardware.measure_calls,
                self.hardware.temperature_calls,
                self.hardware.humidity_calls,
            ),
            expected_calls[stage],
        )

    def assert_propagated_error(self, error, stage="measure"):
        setattr(self.hardware, stage + "_error", error)

        with self.assertRaises(type(error)) as context:
            self.first_measurement()

        self.assertIs(context.exception, error)

        self.assert_stats(
            attempts=1,
            last_attempt=2000,
        )


class TestDHT22Initialization(DHT22TestCase):

    def test_initial_statistics(self):
        self.assert_stats()

    def test_constructor_does_not_measure(self):
        self.assertEqual(self.hardware.measure_calls, 0)
        self.assertEqual(self.hardware.temperature_calls, 0)
        self.assertEqual(self.hardware.humidity_calls, 0)

    def test_injected_sensor_is_used(self):
        result = self.first_measurement()

        self.assert_measurement(result, 2000)
        self.assertEqual(self.hardware.measure_calls, 1)

    def test_injected_clock_is_used(self):
        clock = FakeClock(50000)
        hardware = FakeDHT22(clock)

        sensor = self.create_sensor(
            sensor=hardware,
            clock=clock,
        )

        clock.advance(2000)

        self.assert_measurement(sensor.poll(), 52000)

    def test_injected_ticks_difference_is_used(self):
        difference = Mock(side_effect=self.clock.ticks_diff)

        sensor = self.create_sensor(ticks_diff=difference)

        self.clock.advance(2000)

        self.assert_measurement(sensor.poll(), 2000)
        difference.assert_called_once_with(2000, 0)

    def test_default_native_sensor_construction(self):
        machine = types.ModuleType("machine")
        dht = types.ModuleType("dht")

        machine.Pin = Mock()
        dht.DHT22 = Mock(return_value=self.hardware)

        with patch.dict(
            sys.modules,
            {"machine": machine, "dht": dht},
        ):
            sensor = self.create_sensor(sensor=None)

        machine.Pin.assert_called_once_with(DHT22_PIN)
        dht.DHT22.assert_called_once_with(machine.Pin.return_value)

        self.assert_stats(sensor=sensor)
        self.assertEqual(self.hardware.measure_calls, 0)

    def test_custom_native_pin(self):
        machine = types.ModuleType("machine")
        dht = types.ModuleType("dht")

        machine.Pin = Mock()
        dht.DHT22 = Mock(return_value=self.hardware)

        with patch.dict(
            sys.modules,
            {"machine": machine, "dht": dht},
        ):
            self.create_sensor(pin=7, sensor=None)

        machine.Pin.assert_called_once_with(7)
        dht.DHT22.assert_called_once_with(machine.Pin.return_value)

    def test_default_native_clock_functions(self):
        native_time = types.ModuleType("time")
        native_time.ticks_ms = self.clock
        native_time.ticks_diff = self.clock.ticks_diff

        for overrides in (
            {"clock": None},
            {"ticks_diff": None},
            {"clock": None, "ticks_diff": None},
        ):
            with self.subTest(overrides=overrides):
                self.clock.now = 0

                with patch.dict(sys.modules, {"time": native_time}):
                    sensor = self.create_sensor(**overrides)

                self.clock.advance(2000)

                self.assert_measurement(sensor.poll(), 2000)


class TestDHT22Configuration(DHT22TestCase):

    def test_invalid_pin_types(self):
        for value in (True, False, 2.0, "2", b"2", [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.create_sensor(pin=value)

    def test_negative_pin(self):
        for value in (-1, -100):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.create_sensor(pin=value)

    def test_invalid_interval_types(self):
        for value in (True, False, 2000.0, "2000", [], {}):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    self.create_sensor(interval_ms=value)

    def test_interval_below_minimum(self):
        for value in (-1, 0, 1, DHT22_MIN_INTERVAL_MS - 1):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.create_sensor(interval_ms=value)

    def test_interval_above_maximum(self):
        for value in (
            DHT22_MAX_INTERVAL_MS + 1,
            TICKS_HALF_PERIOD - 1,
            TICKS_HALF_PERIOD,
            TICKS_PERIOD,
            10 ** 12,
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.create_sensor(interval_ms=value)

    def test_valid_interval_boundaries(self):
        for interval in (
            DHT22_MIN_INTERVAL_MS,
            DHT22_MEASUREMENT_INTERVAL_MS,
            DHT22_MAX_INTERVAL_MS,
        ):
            with self.subTest(interval=interval):
                clock = FakeClock()
                hardware = FakeDHT22(clock)

                sensor = self.create_sensor(
                    interval_ms=interval,
                    clock=clock,
                    sensor=hardware,
                )

                clock.advance(2000)
                self.assert_measurement(sensor.poll(), 2000)

                clock.advance(interval - 1)
                self.assertIsNone(sensor.poll())

                clock.advance(1)
                self.assert_measurement(
                    sensor.poll(),
                    2000 + interval,
                )

    def test_non_callable_time_dependencies(self):
        for name in ("clock", "ticks_diff"):
            for value in (False, 1, "invalid", []):
                with self.subTest(name=name, value=value):
                    with self.assertRaises(TypeError):
                        self.create_sensor(**{name: value})

    def test_invalid_sensor_interface(self):
        for name in ("measure", "temperature", "humidity"):
            for missing in (True, False):
                with self.subTest(name=name, missing=missing):
                    methods = {
                        "measure": lambda: None,
                        "temperature": lambda: 23.5,
                        "humidity": lambda: 42.0,
                    }

                    if missing:
                        del methods[name]
                    else:
                        methods[name] = 123

                    hardware = types.SimpleNamespace(**methods)

                    with self.assertRaises(TypeError):
                        self.create_sensor(sensor=hardware)


class TestDHT22Scheduling(DHT22TestCase):

    def test_immediate_poll_returns_none(self):
        self.assertIsNone(self.sensor.poll())
        self.assertEqual(self.hardware.measure_calls, 0)

    def test_startup_delay_before_boundary(self):
        self.clock.advance(1999)

        self.assertIsNone(self.sensor.poll())
        self.assert_stats()

    def test_first_measurement_at_boundary(self):
        self.assert_measurement(self.first_measurement(), 2000)

    def test_startup_delay_with_custom_interval(self):
        sensor = self.create_sensor(interval_ms=60000)

        self.clock.advance(1999)
        self.assertIsNone(sensor.poll())

        self.clock.advance(1)
        self.assert_measurement(sensor.poll(), 2000)

    def test_default_interval_before_boundary(self):
        self.first_measurement()
        self.clock.advance(9999)

        self.assertIsNone(self.sensor.poll())
        self.assertEqual(self.hardware.measure_calls, 1)

    def test_default_interval_at_boundary(self):
        self.first_measurement()

        self.assert_measurement(self.next_measurement(), 12000)

    def test_repeated_polling_does_not_repeat_measurement(self):
        self.first_measurement()

        for _ in range(1000):
            self.assertIsNone(self.sensor.poll())

        self.assertEqual(self.hardware.measure_calls, 1)

    def test_no_catchup_measurements(self):
        self.first_measurement()
        self.clock.advance(60000)

        self.assert_measurement(self.sensor.poll(), 62000)
        self.assertIsNone(self.sensor.poll())
        self.assertEqual(self.hardware.measure_calls, 2)

    def test_interval_uses_actual_attempt_start(self):
        self.hardware.duration_ms = 25

        self.assert_measurement(self.first_measurement(), 2025)

        self.clock.advance(9974)
        self.assertIsNone(self.sensor.poll())

        self.clock.advance(1)
        self.assert_measurement(self.sensor.poll(), 12025)

        self.assert_stats(
            attempts=2,
            successes=2,
            last_attempt=12000,
            last_success=12025,
        )

    def test_delayed_first_poll_uses_actual_start(self):
        self.clock.advance(15000)

        self.assert_measurement(self.sensor.poll(), 15000)

        self.clock.advance(9999)
        self.assertIsNone(self.sensor.poll())

        self.clock.advance(1)
        self.assert_measurement(self.sensor.poll(), 25000)


class TestDHT22Measurements(DHT22TestCase):

    def test_measurement_structure(self):
        self.assert_measurement(self.first_measurement(), 2000)

    def test_timestamp_recorded_after_measurement(self):
        self.hardware.duration_ms = 125

        self.assert_measurement(self.first_measurement(), 2125)

        self.assert_stats(
            attempts=1,
            successes=1,
            last_attempt=2000,
            last_success=2125,
        )

    def test_identical_values_are_new_measurements(self):
        first = self.first_measurement()
        second = self.next_measurement()

        self.assert_measurement(first, 2000)
        self.assert_measurement(second, 12000)
        self.assertIsNot(first, second)

    def test_raw_values_are_not_validated_here(self):
        self.hardware.temperature_value = 999
        self.hardware.humidity_value = -10

        self.assert_measurement(
            self.first_measurement(),
            2000,
            temperature=999,
            humidity=-10,
        )

    def test_measurement_snapshots_are_independent(self):
        first = self.first_measurement()

        first["temperature"] = 999
        first["humidity"] = -10
        first["received_ms"] = -1

        self.assert_measurement(self.next_measurement(), 12000)


class TestDHT22CommunicationErrors(DHT22TestCase):

    def test_measure_oserror(self):
        self.assert_handled_error("measure", OSError(110))

    def test_temperature_oserror(self):
        self.assert_handled_error("temperature", OSError(110))

    def test_humidity_oserror(self):
        self.assert_handled_error("humidity", OSError(110))

    def test_measure_checksum_error(self):
        self.assert_handled_error(
            "measure",
            Exception("checksum error"),
        )

    def test_temperature_checksum_error(self):
        self.assert_handled_error(
            "temperature",
            Exception("checksum error"),
        )

    def test_humidity_checksum_error(self):
        self.assert_handled_error(
            "humidity",
            Exception("checksum error"),
        )

    def test_oserror_codes_and_subclasses(self):
        for error in (
            OSError(5),
            OSError(110),
            TimeoutError("timeout"),
        ):
            with self.subTest(error=error):
                self.setUp()
                self.assert_handled_error("measure", error)

    def test_failed_attempt_uses_start_timestamp(self):
        self.hardware.duration_ms = 125
        self.hardware.measure_error = OSError(110)

        self.assertIsNone(self.first_measurement())

        self.assert_stats(
            attempts=1,
            errors=1,
            consecutive=1,
            last_attempt=2000,
        )

        self.clock.advance(9874)
        self.assertIsNone(self.sensor.poll())

        self.clock.advance(1)
        self.assertIsNone(self.sensor.poll())

        self.assert_stats(
            attempts=2,
            errors=2,
            consecutive=2,
            last_attempt=12000,
        )


class TestDHT22UnexpectedExceptions(DHT22TestCase):

    def test_unknown_plain_exception(self):
        self.assert_propagated_error(Exception("unknown error"))

    def test_runtime_error(self):
        self.assert_propagated_error(RuntimeError("driver failure"))

    def test_checksum_like_exception_types(self):
        for error in (
            RuntimeError("checksum error"),
            ValueError("checksum error"),
            TypeError("checksum error"),
            ChecksumErrorSubclass("checksum error"),
        ):
            with self.subTest(error=error):
                self.setUp()
                self.assert_propagated_error(error)

    def test_checksum_like_exception_arguments(self):
        for error in (
            Exception(),
            Exception("Checksum error"),
            Exception("checksum error "),
            Exception("checksum error", 1),
        ):
            with self.subTest(error=error):
                self.setUp()
                self.assert_propagated_error(error)

    def test_unexpected_errors_at_all_read_stages(self):
        for stage in ("measure", "temperature", "humidity"):
            with self.subTest(stage=stage):
                self.setUp()
                self.assert_propagated_error(
                    RuntimeError("unexpected failure"),
                    stage,
                )

    def test_base_exceptions_are_not_suppressed(self):
        for error in (KeyboardInterrupt(), SystemExit(1)):
            with self.subTest(error=error):
                self.setUp()
                self.assert_propagated_error(error)


class TestDHT22Recovery(DHT22TestCase):

    def test_recovery_after_oserror(self):
        self.hardware.measure_error = OSError(110)
        self.assertIsNone(self.first_measurement())

        self.hardware.measure_error = None

        self.assert_measurement(self.next_measurement(), 12000)

        self.assert_stats(
            attempts=2,
            successes=1,
            errors=1,
            last_attempt=12000,
            last_success=12000,
        )

    def test_recovery_after_checksum_error(self):
        self.hardware.measure_error = Exception("checksum error")
        self.assertIsNone(self.first_measurement())

        self.hardware.measure_error = None

        self.assert_measurement(self.next_measurement(), 12000)

        self.assert_stats(
            attempts=2,
            successes=1,
            errors=1,
            last_attempt=12000,
            last_success=12000,
        )

    def test_three_consecutive_errors_and_recovery(self):
        self.hardware.measure_error = Exception("checksum error")

        self.clock.advance(2000)

        for index in range(3):
            self.assertIsNone(self.sensor.poll())

            self.assert_stats(
                attempts=index + 1,
                errors=index + 1,
                consecutive=index + 1,
                last_attempt=2000 + index * 10000,
            )

            self.clock.advance(10000)

        self.hardware.measure_error = None

        self.assert_measurement(self.sensor.poll(), 32000)

        self.assert_stats(
            attempts=4,
            successes=1,
            errors=3,
            last_attempt=32000,
            last_success=32000,
        )

    def test_no_immediate_retry_after_error(self):
        for error in (OSError(110), Exception("checksum error")):
            with self.subTest(error=error):
                self.setUp()
                self.hardware.measure_error = error

                self.assertIsNone(self.first_measurement())

                for _ in range(1000):
                    self.assertIsNone(self.sensor.poll())

                self.clock.advance(9999)
                self.assertIsNone(self.sensor.poll())
                self.assertEqual(self.hardware.measure_calls, 1)

                self.clock.advance(1)
                self.assertIsNone(self.sensor.poll())
                self.assertEqual(self.hardware.measure_calls, 2)

    def test_mixed_communication_errors_and_recovery(self):
        self.assert_measurement(self.first_measurement(), 2000)

        self.hardware.measure_error = OSError(110)
        self.assertIsNone(self.next_measurement())

        self.hardware.measure_error = Exception("checksum error")
        self.assertIsNone(self.next_measurement())

        self.assert_stats(
            attempts=3,
            successes=1,
            errors=2,
            consecutive=2,
            last_attempt=22000,
            last_success=2000,
        )

        self.hardware.measure_error = None

        self.assert_measurement(self.next_measurement(), 32000)

        self.assert_stats(
            attempts=4,
            successes=2,
            errors=2,
            last_attempt=32000,
            last_success=32000,
        )


class TestDHT22TickWraparound(DHT22TestCase):

    def test_startup_delay_across_wrap(self):
        self.clock.now = TICKS_PERIOD - 1000
        self.sensor = self.create_sensor()

        self.clock.advance(1999)
        self.assertIsNone(self.sensor.poll())

        self.clock.advance(1)
        self.assert_measurement(self.sensor.poll(), 1000)

    def test_default_interval_across_wrap(self):
        self.clock.now = TICKS_PERIOD - 3000
        self.sensor = self.create_sensor()

        self.assert_measurement(
            self.first_measurement(),
            TICKS_PERIOD - 1000,
        )

        self.clock.advance(9999)
        self.assertIsNone(self.sensor.poll())

        self.clock.advance(1)
        self.assert_measurement(self.sensor.poll(), 9000)

    def test_maximum_interval_across_wrap(self):
        self.clock.now = TICKS_PERIOD - 5000

        self.sensor = self.create_sensor(
            interval_ms=DHT22_MAX_INTERVAL_MS,
        )

        self.assert_measurement(
            self.first_measurement(),
            TICKS_PERIOD - 3000,
        )

        self.clock.advance(DHT22_MAX_INTERVAL_MS - 1)
        self.assertIsNone(self.sensor.poll())

        self.clock.advance(1)
        self.assert_measurement(self.sensor.poll(), 3597000)

    def test_measurement_completion_across_wrap(self):
        self.clock.now = TICKS_PERIOD - 2010
        self.hardware.duration_ms = 25
        self.sensor = self.create_sensor()

        self.assert_measurement(self.first_measurement(), 15)

        self.assert_stats(
            attempts=1,
            successes=1,
            last_attempt=TICKS_PERIOD - 10,
            last_success=15,
        )


class TestDHT22Statistics(DHT22TestCase):

    def test_successful_measurement_statistics(self):
        self.first_measurement()
        self.next_measurement()

        self.assert_stats(
            attempts=2,
            successes=2,
            last_attempt=12000,
            last_success=12000,
        )

    def test_last_success_preserved_after_error(self):
        self.first_measurement()

        self.hardware.measure_error = OSError(110)
        self.assertIsNone(self.next_measurement())

        self.assert_stats(
            attempts=2,
            successes=1,
            errors=1,
            consecutive=1,
            last_attempt=12000,
            last_success=2000,
        )

    def test_statistics_snapshot_is_independent(self):
        self.first_measurement()

        snapshot = self.sensor.get_stats()

        snapshot["measurement_attempts"] = 999
        snapshot["measurement_errors"] = 999
        snapshot["last_success_ms"] = -1

        self.assert_stats(
            attempts=1,
            successes=1,
            last_attempt=2000,
            last_success=2000,
        )

        self.assertIsNot(snapshot, self.sensor.get_stats())

    def test_old_statistics_snapshot_remains_unchanged(self):
        snapshot = self.sensor.get_stats()

        self.first_measurement()
        self.next_measurement()

        self.assertEqual(snapshot["measurement_attempts"], 0)
        self.assertEqual(snapshot["successful_measurements"], 0)
        self.assertIsNone(snapshot["last_success_ms"])


class TestDHT22InstanceIsolation(DHT22TestCase):

    def test_independent_measurement_schedules(self):
        second_clock = FakeClock()
        second_hardware = FakeDHT22(second_clock)

        second = self.create_sensor(
            clock=second_clock,
            sensor=second_hardware,
        )

        self.assert_measurement(self.first_measurement(), 2000)

        self.assertIsNone(second.poll())
        self.assertEqual(second_hardware.measure_calls, 0)

        second_clock.advance(2000)

        self.assert_measurement(second.poll(), 2000)
        self.assertEqual(self.hardware.measure_calls, 1)

    def test_independent_error_statistics(self):
        second_clock = FakeClock()
        second_hardware = FakeDHT22(second_clock)

        second = self.create_sensor(
            clock=second_clock,
            sensor=second_hardware,
        )

        self.hardware.measure_error = Exception("checksum error")

        self.assertIsNone(self.first_measurement())

        second_clock.advance(2000)
        self.assert_measurement(second.poll(), 2000)

        self.assert_stats(
            attempts=1,
            errors=1,
            consecutive=1,
            last_attempt=2000,
        )

        self.assert_stats(
            attempts=1,
            successes=1,
            last_attempt=2000,
            last_success=2000,
            sensor=second,
        )


if __name__ == "__main__":
    unittest.main()
