# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added

- Initial repository structure.
- MIT license.
- Project README.
- Git ignore and line-ending configuration.
- Standalone system architecture.
- Detailed application architecture documentation.
- Hardware and component documentation.
- Wiring documentation with verified display GPIO allocation.
- Development environment and firmware installation instructions.
- Hardware testing documentation with recorded measurements.
- Seven reusable hardware diagnostic scripts:
  - firmware_check.py
  - display_test.py
  - dht22_test.py
  - ble_scan.py
  - ruuvi_scan.py
  - dht22_display_test.py
  - integration_test.py
- Diagnostic execution instructions and acceptance criteria.
- Six photographs documenting hardware modifications,
  prototype assembly and physical display validation.
- Manufacturer schematic reference for the Pico Display Pack 2.0.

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

### Diagnostic Validation

- Firmware verification: all six required runtime modules imported.
- Display verification: 320 x 240 resolution, five test colors
  and text rendering physically verified.
- Standalone DHT22 test: 10 successful measurements, zero errors.
- Passive BLE scan: 379 advertisements received in 10 seconds.
- Ruuvi RAWv2 scan: 20 matching advertisements detected in 30 seconds.
- DHT22 and display integration: 10 successful measurements,
  zero errors and physical display verification.
- Full system integration retest:
  - 300-second measurement phase.
  - 60 successful DHT22 measurements.
  - Zero measurement errors.
  - 5,585 BLE advertisements received.
  - 216 Ruuvi RAWv2 advertisements detected.
  - Latest Ruuvi RSSI: -73 dBm.
  - Initial free heap: 267,760 bytes.
  - Minimum observed free heap: 267,632 bytes.
  - Final free heap: 267,712 bytes.
  - Maximum observed heap reduction: 128 bytes.
  - Final observed heap reduction: 48 bytes.
  - Successful Bluetooth shutdown after testing.
- All seven reusable diagnostic scripts passed functional validation.
- The original 60-cycle integration acceptance criterion was met
  during the successful retest.

### Changed

- Updated the project README with the latest validation results,
  prototype photographs and technical documentation links.
- Updated testing documentation while preserving historical results.
- Marked the 60-cycle integration retest (T12) as passed.
- Replaced planned diagnostic documentation with completed procedures.
- Removed unnecessary placeholder files from populated directories.
- Removed camera-specific and potentially identifying metadata
  from all six project photographs while preserving orientation.

### Known Issues

- The DHT22 power connector requires improved mechanical retention
  before final enclosure assembly.

### Pending

- RuuviTag RAWv2 decoder implementation and automated tests.
- Dedicated RuuviTag activation and MAC filtering.
- Sensor measurement validation and freshness monitoring.
- Production application development.
- Production display layout and navigation.
- Button and RGB status LED validation.
- Automatic startup and power-cycle recovery testing.
- Standalone USB power supply validation.
- Power consumption measurements.
- Long-term stability testing.
- Permanent mechanical connector retention.
- Final enclosure validation.
