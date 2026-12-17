# SPDX-License-Identifier: MIT

"""Sensor-specific measurement validation."""

if globals().get("__package__"):
    from . import config
else:
    import config


def _number_in_range(value, minimum, maximum):
    """Accept finite integer or floating-point values in range."""
    if type(value) not in (int, float):
        return False

    # Ordered comparisons reject NaN and infinities.
    return minimum <= value <= maximum


def _integer_in_range(value, minimum, maximum):
    """Accept integers only, excluding boolean values."""
    return (
        type(value) is int
        and minimum <= value <= maximum
    )


def _valid_timestamp(value):
    """Validate the structure of a monotonic timestamp."""
    return type(value) is int and value >= 0


def validate_dht22(measurement):
    """Return (valid, reason) without modifying the input.

    Required fields are temperature, humidity and received_ms.
    The reason is None for an accepted measurement.
    """
    if not isinstance(measurement, dict):
        return False, "invalid_measurement"

    if not _number_in_range(
        measurement.get("temperature"),
        config.DHT22_TEMPERATURE_MIN_C,
        config.DHT22_TEMPERATURE_MAX_C,
    ):
        return False, "invalid_temperature"

    if not _number_in_range(
        measurement.get("humidity"),
        config.DHT22_HUMIDITY_MIN_PERCENT,
        config.DHT22_HUMIDITY_MAX_PERCENT,
    ):
        return False, "invalid_humidity"

    if not _valid_timestamp(
        measurement.get("received_ms")
    ):
        return False, "invalid_timestamp"

    return True, None


def validate_ruuvi(measurement):
    """Return (valid, reason) without modifying the input.

    Environmental measurements and reception metadata are
    required. Optional RAWv2 fields are not acceptance criteria.
    Sensor identity and duplicate filtering belong to the receiver.
    """
    if not isinstance(measurement, dict):
        return False, "invalid_measurement"

    if not _integer_in_range(
        measurement.get("data_format"), 5, 5
    ):
        return False, "invalid_data_format"

    if not _number_in_range(
        measurement.get("temperature"),
        config.RUUVI_TEMPERATURE_MIN_C,
        config.RUUVI_TEMPERATURE_MAX_C,
    ):
        return False, "invalid_temperature"

    if not _number_in_range(
        measurement.get("humidity"),
        config.RUUVI_HUMIDITY_MIN_PERCENT,
        config.RUUVI_HUMIDITY_MAX_PERCENT,
    ):
        return False, "invalid_humidity"

    if not _number_in_range(
        measurement.get("pressure"),
        config.RUUVI_PRESSURE_MIN_HPA,
        config.RUUVI_PRESSURE_MAX_HPA,
    ):
        return False, "invalid_pressure"

    if not _integer_in_range(
        measurement.get("measurement_sequence"),
        config.RUUVI_SEQUENCE_MIN,
        config.RUUVI_SEQUENCE_MAX,
    ):
        return False, "invalid_sequence"

    if not _integer_in_range(
        measurement.get("rssi"),
        config.RUUVI_RSSI_MIN_DBM,
        config.RUUVI_RSSI_MAX_DBM,
    ):
        return False, "invalid_rssi"

    if not _valid_timestamp(
        measurement.get("received_ms")
    ):
        return False, "invalid_timestamp"

    return True, None
