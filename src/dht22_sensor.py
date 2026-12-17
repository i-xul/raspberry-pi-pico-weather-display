# SPDX-License-Identifier: MIT

"""Scheduled DHT22 measurements for the Pico weather display."""

if globals().get("__package__"):
    from .config import (
        DHT22_PIN,
        DHT22_MEASUREMENT_INTERVAL_MS,
        DHT22_MIN_INTERVAL_MS,
        DHT22_MAX_INTERVAL_MS,
    )
else:
    from config import (
        DHT22_PIN,
        DHT22_MEASUREMENT_INTERVAL_MS,
        DHT22_MIN_INTERVAL_MS,
        DHT22_MAX_INTERVAL_MS,
    )


class DHT22Sensor:
    """Acquire DHT22 measurements at controlled intervals.

    Polling does not sleep or wait for the next scheduled measurement.
    The underlying hardware measurement itself is synchronous.
    """

    def __init__(
        self,
        pin=None,
        interval_ms=None,
        sensor=None,
        clock=None,
        ticks_diff=None,
    ):
        """Initialize the sensor and its measurement schedule."""
        if pin is None:
            pin = DHT22_PIN

        if interval_ms is None:
            interval_ms = DHT22_MEASUREMENT_INTERVAL_MS

        if type(pin) is not int:
            raise TypeError("DHT22 pin must be an integer")

        if pin < 0:
            raise ValueError("DHT22 pin must not be negative")

        if type(interval_ms) is not int:
            raise TypeError(
                "DHT22 measurement interval must be an integer"
            )

        if interval_ms < DHT22_MIN_INTERVAL_MS:
            raise ValueError(
                "DHT22 measurement interval is too short"
            )

        if interval_ms > DHT22_MAX_INTERVAL_MS:
            raise ValueError(
                "DHT22 measurement interval is too long"
            )

        if clock is not None and not callable(clock):
            raise TypeError("Clock must be callable")

        if ticks_diff is not None and not callable(ticks_diff):
            raise TypeError("Ticks difference function must be callable")

        if clock is None or ticks_diff is None:
            import time

            if clock is None:
                clock = time.ticks_ms

            if ticks_diff is None:
                ticks_diff = time.ticks_diff

        if sensor is None:
            import machine
            import dht

            sensor = dht.DHT22(machine.Pin(pin))

        for method in ("measure", "temperature", "humidity"):
            if not callable(getattr(sensor, method, None)):
                raise TypeError(
                    "DHT22 sensor must provide " + method + "()"
                )

        self._sensor = sensor
        self._clock = clock
        self._ticks_diff = ticks_diff
        self._interval_ms = interval_ms

        self._created_ms = self._clock()
        self._last_attempt_ms = None
        self._last_success_ms = None

        self._stats = {
            "measurement_attempts": 0,
            "successful_measurements": 0,
            "measurement_errors": 0,
            "consecutive_errors": 0,
        }

    def poll(self):
        """Return a new measurement when due, otherwise None.

        Expected sensor communication errors are counted without
        immediately retrying the measurement.
        """
        now = self._clock()

        if self._last_attempt_ms is None:
            reference_ms = self._created_ms
            required_interval = DHT22_MIN_INTERVAL_MS
        else:
            reference_ms = self._last_attempt_ms
            required_interval = self._interval_ms

        elapsed = self._ticks_diff(now, reference_ms)

        if elapsed < required_interval:
            return None

        # Schedule subsequent attempts from this actual start time.
        self._last_attempt_ms = now
        self._stats["measurement_attempts"] += 1

        try:
            self._sensor.measure()
            temperature = self._sensor.temperature()
            humidity = self._sensor.humidity()
        except Exception as error:
            # MicroPython DHT uses a plain Exception for checksum errors.
            # Propagate all other unexpected exceptions unchanged.
            if not isinstance(error, OSError):
                if not (
                    type(error) is Exception
                    and error.args == ("checksum error",)
                ):
                    raise

            self._stats["measurement_errors"] += 1
            self._stats["consecutive_errors"] += 1
            return None

        received_ms = self._clock()

        self._last_success_ms = received_ms
        self._stats["successful_measurements"] += 1
        self._stats["consecutive_errors"] = 0

        return {
            "temperature": temperature,
            "humidity": humidity,
            "received_ms": received_ms,
        }

    def get_stats(self):
        """Return an independent snapshot of measurement statistics."""
        stats = self._stats.copy()

        stats["last_attempt_ms"] = self._last_attempt_ms
        stats["last_success_ms"] = self._last_success_ms

        return stats
