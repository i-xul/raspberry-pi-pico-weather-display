# SPDX-License-Identifier: MIT

"""Application configuration for the Pico weather display."""

BLE_SCAN_DURATION_MS = 0
BLE_SCAN_INTERVAL_US = 30000
BLE_SCAN_WINDOW_US = 30000
BLE_SCAN_ACTIVE = False

BLE_QUEUE_CAPACITY = 16
BLE_POLL_INTERVAL_MS = 50

# DHT22 sensor configuration
DHT22_PIN = 2
DHT22_MEASUREMENT_INTERVAL_MS = 10000
DHT22_MIN_INTERVAL_MS = 2000
DHT22_MAX_INTERVAL_MS = 3600000

PLACEHOLDER_MAC = "C0:00:00:00:00:01"


def parse_mac_address(value):
    """Validate a MAC address and return six bytes."""
    if not isinstance(value, str):
        raise TypeError("MAC address must be a string")

    parts = value.strip().upper().split(":")

    if len(parts) != 6:
        raise ValueError("Invalid MAC address format")

    for part in parts:
        if len(part) != 2:
            raise ValueError("Invalid MAC address format")

        for character in part:
            if character not in "0123456789ABCDEF":
                raise ValueError("Invalid MAC address format")

    normalized = ":".join(parts)

    if normalized in (
        "00:00:00:00:00:00",
        "FF:FF:FF:FF:FF:FF",
        PLACEHOLDER_MAC,
    ):
        raise ValueError("Invalid or placeholder MAC address")

    return bytes(int(part, 16) for part in parts)


def load_target_mac():
    """Load and validate the private target sensor address."""
    try:
        if globals().get("__package__"):
            from .config_local import RUUVI_TARGET_MAC
        else:
            from config_local import RUUVI_TARGET_MAC
    except ImportError:
        raise RuntimeError(
            "Local RuuviTag configuration is missing or incomplete"
        )

    return parse_mac_address(RUUVI_TARGET_MAC)
