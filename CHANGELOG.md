# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added

- Initial repository structure.
- MIT license.
- Project README.
- Git ignore and line-ending configuration.
- Standalone system architecture.

### Hardware

- Raspberry Pi Pico 2 WH.
- Pimoroni Pico Display Pack 2.0.
- Grove DHT22 / AM2302 sensor.
- Modified GPIO headers for simultaneous display and sensor use.
- Dedicated 3.3 V power branch for the DHT22 sensor.

### Validated - 2026-12-14

- Pimoroni MicroPython firmware installation.
- USB serial communication using mpremote.
- Bluetooth LE initialization and passive scanning.
- Ruuvi RAWv2 advertisement detection.
- Physical display operation at 320 x 240 resolution.
- DHT22 standalone test: 10 successful readings, zero failures.
- DHT22 and display integration: 10 successful readings, zero failures.
- Full system integration: 57 successful readings and three timeouts.
- Reception of 12,744 BLE advertisements during integration testing.
- Automatic DHT22 recovery after accidental power disconnection.
- Stable MicroPython heap usage during the integration test.
- Successful Bluetooth LE shutdown after testing.

### Known Issues

- The DHT22 power connector requires improved mechanical retention
  before final enclosure assembly.

### Pending

- Detailed hardware and wiring documentation.
- Reusable diagnostic scripts.
- RuuviTag RAWv2 decoder implementation.
- Dedicated RuuviTag activation and MAC filtering.
- Application development.
- Long-term stability testing.
- Final enclosure and power supply validation.
