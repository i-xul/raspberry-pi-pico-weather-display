# SPDX-License-Identifier: MIT
#
# Adapted from:
# https://github.com/i-xul/raspberry-pi-zero-weather-dashboard
# Original file: src/ruuvi/decoder.py
# Original Git blob: 7e3b5bb88977e2466069ca838466abce31011587
#
# Reused with the original project owner's permission.
# Adapted for MicroPython on Raspberry Pi Pico 2 W.

"""Decoder for RuuviTag Data Format 5 (RAWv2)."""

import struct


MANUFACTURER_ID = 0x0499
DATA_FORMAT = 5
PAYLOAD_LENGTH = 24

INVALID_INT16 = -32768
INVALID_UINT16 = 65535
INVALID_UINT8 = 255
INVALID_BATTERY = 2047
INVALID_TX_POWER = 31
INVALID_MAC = b"\xff" * 6


def decode_rawv2(payload):
    """Decode a RuuviTag RAWv2 manufacturer data payload.

    Unavailable measurement values are returned as None.

    Raises:
        TypeError: If the payload is not bytes.
        ValueError: If the payload length or data format is invalid.
    """
    if not isinstance(payload, bytes):
        raise TypeError("RAWv2 payload must be bytes")

    if len(payload) != PAYLOAD_LENGTH:
        raise ValueError(
            f"Invalid RAWv2 payload length: "
            f"expected {PAYLOAD_LENGTH}, got {len(payload)}"
        )

    if payload[0] != DATA_FORMAT:
        raise ValueError(
            f"Unsupported Ruuvi data format: {payload[0]}"
        )

    (
        temperature_raw,
        humidity_raw,
        pressure_raw,
        acceleration_x_raw,
        acceleration_y_raw,
        acceleration_z_raw,
        power_raw,
        movement_counter_raw,
        measurement_sequence_raw,
    ) = struct.unpack_from(">hHHhhhHBH", payload, 1)

    battery_raw = power_raw >> 5
    tx_power_raw = power_raw & 0x1F

    mac_raw = payload[18:24]

    return {
        "data_format": DATA_FORMAT,
        "temperature": (
            None
            if temperature_raw == INVALID_INT16
            else round(temperature_raw * 0.005, 3)
        ),
        "humidity": (
            None
            if humidity_raw == INVALID_UINT16
            else round(humidity_raw * 0.0025, 4)
        ),
        "pressure": (
            None
            if pressure_raw == INVALID_UINT16
            else (pressure_raw + 50000) / 100
        ),
        "acceleration_x_mg": (
            None
            if acceleration_x_raw == INVALID_INT16
            else acceleration_x_raw
        ),
        "acceleration_y_mg": (
            None
            if acceleration_y_raw == INVALID_INT16
            else acceleration_y_raw
        ),
        "acceleration_z_mg": (
            None
            if acceleration_z_raw == INVALID_INT16
            else acceleration_z_raw
        ),
        "battery_voltage_mv": (
            None
            if battery_raw == INVALID_BATTERY
            else battery_raw + 1600
        ),
        "tx_power_dbm": (
            None
            if tx_power_raw == INVALID_TX_POWER
            else tx_power_raw * 2 - 40
        ),
        "movement_counter": (
            None
            if movement_counter_raw == INVALID_UINT8
            else movement_counter_raw
        ),
        "measurement_sequence": (
            None
            if measurement_sequence_raw == INVALID_UINT16
            else measurement_sequence_raw
        ),
        "mac_address": (
            None
            if mac_raw == INVALID_MAC
            else ":".join(f"{byte:02X}" for byte in mac_raw)
        ),
    }
