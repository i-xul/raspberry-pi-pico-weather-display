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
- Hardware-independent Ruuvi RAWv2 decoder:
  - src/ruuvi_decoder.py
  - Support for all 12 decoded fields, including the data format.
  - Payload type, length and data format validation.
  - Handling of unavailable RAWv2 measurement values.
- Automated desktop Python unit tests:
  - tests/test_ruuvi_decoder.py
  - 15 functional test cases.
- MicroPython decoder diagnostic:
  - diagnostics/ruuvi_decoder_test.py
  - 15 functional test cases.
  - 1,000 repeated payload decodes.
  - Floating-point tolerance checks.
  - Heap monitoring and execution time measurement.
- Source provenance and original Git blob references for reused code.
- Official RAWv2 protocol and test vector references.
- Reproducible mount-based MicroPython decoder testing.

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

### RAWv2 Decoder Validation

- Desktop Python 3.13.16:
  - Decoder and unit test syntax validation passed.
  - All 15 unit tests passed.
  - All 15 regression tests passed after adding source references.
- Pimoroni MicroPython 3.4.0, MicroPython v1.29.0-2:
  - RAWv2 struct size: 17 bytes, excluding format and MAC fields.
  - Positional struct.unpack_from offset verified.
  - All 15 functional tests passed.
  - Zero failed functional tests.
  - Floating-point tolerance: 0.00005.
  - 1,000 repeated payload decodes completed successfully.
  - Repeated decoding test duration: 1,678 ms.
  - Free heap before decoder import: 415,312 bytes.
  - Free heap after decoder import: 413,552 bytes.
  - Observed import heap reduction: 1,760 bytes.
  - Initial free heap during repeated decoding: 412,464 bytes.
  - Minimum sampled free heap: 412,464 bytes.
  - Final free heap: 412,464 bytes.
  - Maximum sampled heap reduction: 0 bytes.
  - Final heap reduction: 0 bytes.
- All sampled heap checkpoints remained unchanged during
  the repeated decoding test.
- Temporary source directory mounting with mpremote verified.
- Pico root filesystem remained empty after testing.

The recorded execution time includes test assertions,
garbage collection and diagnostic output.

The heap observations do not establish peak allocation
requirements or long-term memory leak absence.

Live BLE measurement decoding and dedicated sensor
identification remain pending.

### Changed

- Updated the project README with the latest validation results,
  prototype photographs and technical documentation links.
- Updated testing documentation while preserving historical results.
- Marked the 60-cycle integration retest (T12) as passed.
- Replaced planned diagnostic documentation with completed procedures.
- Removed unnecessary placeholder files from populated directories.
- Removed camera-specific and potentially identifying metadata
  from all six project photographs while preserving orientation.
- Adapted the RAWv2 decoder and its original unit tests from
  the Raspberry Pi Zero weather dashboard project with the
  original project owner's permission under the MIT license.
- Removed desktop-only typing dependencies from the decoder.
- Adapted struct.unpack_from to use a positional offset for
  MicroPython compatibility.
- Retained the original RAWv2 decoding behavior and test coverage.
- Removed placeholder files from the populated src and tests
  directories.
- Updated the README with decoder implementation details,
  software validation results and reproducible test commands.

### Known Issues

- The DHT22 power connector requires improved mechanical retention
  before final enclosure assembly.

### Pending

- Live RuuviTag RAWv2 measurement decoding and BLE integration.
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
