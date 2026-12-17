# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Production Measurement Validation - 2026-12-17

#### Added

- Hardware-independent production measurement validation module.
- Separate DHT22 and RuuviTag validation functions.
- Fourteen centralized measurement acceptance limit constants.
- Inclusive sensor-specific environmental measurement ranges.
- Required timestamp and RAWv2 reception metadata checks.
- Stable rejection reason identifiers.
- Rejection of unavailable values, incorrect types, boolean
  values, NaN and infinities.
- Fifty-one permanent validation unit tests.
- Two additional configuration unit tests.

#### Validated

- Complete Windows regression: 227/227 tests passed.
- Native MicroPython validation: 243 assertions passed.
- Repeated validation: 40000 calls completed in 7321 ms.
- Sampled heap reduction of 80 bytes during repeated validation.
- Two-minute simultaneous physical sensor validation.
- Twelve accepted DHT22 measurements.
- Forty-eight accepted RuuviTag measurements.
- Zero rejected physical measurements.
- Zero DHT22 acquisition, BLE decoding, scan or queue
  overflow errors during the physical validation.
- Stable sampled physical test heap of 395872 bytes.
- Independent cleanup restored 426880 bytes of free heap.

#### Changed

- Measurement validation is now an implemented production component.
- Updated the automated test inventory from 174 to 227 tests.
- Updated the architecture and diagnostic documentation.
- Independent sensor state management and freshness monitoring
  are the next implementation priorities.

#### Limitations

- Application state updates and last-valid-value preservation
  are not implemented by the validation module itself.
- Timestamp validation checks type and non-negativity only.
- Full application integration, display rendering, automatic
  startup and standalone endurance testing remain pending.
- The latest regression has been validated on Windows and
  the physical Pico; the corresponding Ubuntu regression
  has not yet been performed.

### Production DHT22 Acquisition - 2026-12-17

#### Added

- Production `DHT22Sensor` acquisition module.
- Centralized GPIO and measurement interval configuration.
- Two-second initial stabilization delay.
- Default ten-second measurement interval.
- Supported interval range from 2000 to 3600000 ms.
- Wraparound-safe monotonic measurement scheduling.
- Independent measurement and diagnostic snapshots.
- Injectable sensor and timing dependencies for testing.
- Sixty permanent DHT22 unit tests in ten test classes.
- Seven additional configuration tests compared with the
  previous BLE receiver release.

#### Fixed

- Rejection of excessively long measurement intervals
  that could exceed the valid monotonic tick difference
  range and prevent subsequent scheduled measurements.
- Native MicroPython DHT22 checksum error handling.
- Preservation of unexpected exceptions instead of
  treating every exception as a recoverable sensor error.

#### Validated

- Final Windows desktop regression: 174/174 tests passed.
- Native MicroPython sensor construction and timing APIs.
- Simulated measurement scheduling and tick wraparound.
- Communication error handling and subsequent recovery.
- Native checksum exception behavior using an injected
  DHT buffer reader.
- Repeated simulated acquisition and resource lifecycle
  regression.
- Standalone physical DHT22 measurements: 40/40 passed.
- Combined DHT22 and BLE validation: six physical phases.
- Combined DHT22 measurements: 257/257 successful.
- Combined BLE advertisements received: 87,712.
- Combined new RuuviTag measurements: 809.
- Thirty-minute continuous combined sensor operation.
- Zero BLE queue overflows during combined validation.
- Maximum observed queue high watermark: two of sixteen.
- Stable sampled heap observations and successful
  independent runtime cleanup.

#### Development Environment

- Windows Python 3.13.16 and mpremote 1.29.0.
- Ubuntu 24.04 LTS development environment prepared
  using Python 3.12.3 and an isolated virtual environment.
- Intermediate 114-test revision validated on Ubuntu.
- Physical USB validation continued on Windows because
  the Pico was not enumerated by the Ubuntu USB host.

#### Diagnostic History

- Initial standalone production hardware validation
  failed all 40 DHT22 attempts while sensor wires were
  disconnected.
- Reconnecting the wires restored all 40 measurements
  without a production software change.
- The failed run and successful retest are retained as
  separate validation results.
- The exact cause of the Ubuntu USB enumeration problem
  was not conclusively established.

#### Documentation

- Updated production status, DHT22 architecture,
  measurement scheduling and error contracts.
- Recorded desktop, MicroPython, physical and combined
  sensor validation results.
- Documented resource observations and limitations.
- Advanced the implementation roadmap to measurement
  validation.

#### Pending

- Production measurement range validation.
- Independent sensor state and freshness monitoring.
- Display, button and status LED modules.
- Complete standalone application integration.
- Absolute sensor accuracy and power consumption
  measurements.

### Production Bluetooth LE Receiver - 2026-12-16

#### Added

- Production MicroPython-compatible Bluetooth LE receiver
  in `src/ble_receiver.py`.
- Configurable continuous passive BLE scanning.
- Bluetooth advertisement structure validation.
- Ruuvi manufacturer and RAWv2 format identification.
- Target sensor filtering using both advertisement and
  embedded RAWv2 MAC addresses.
- Preallocated bounded FIFO packet queue with 16 usable
  slots and drop-new overflow behavior.
- Packet decoding outside the Bluetooth event handler.
- Consecutive duplicate measurement sequence detection.
- Measurement sequence rollover support.
- Handling of unavailable measurement sequence values.
- RSSI and monotonic reception timestamps.
- Receiver diagnostic counters and queue utilization
  statistics.
- Explicit Bluetooth interface ownership management.
- Repeatable receiver startup and shutdown.
- Local sensor configuration and MAC address validation
  in `src/config.py`.
- Public configuration template in `src/config_example.py`.
- Automated configuration, advertisement classifier,
  packet queue and receiver lifecycle tests.
- Fault injection tests for Bluetooth lifecycle failures.
- IRQ handler reference cleanup tests.

#### Fixed

- MicroPython import compatibility when `__package__`
  is not defined.
- Scan shutdown error accounting.
- Detection of unsuccessful Bluetooth deactivation.
- Cleanup retry behavior following lifecycle failures.
- Preservation of the original startup exception when
  cleanup also fails.
- Retention of stopped receiver references through the
  Bluetooth IRQ handler.

#### Validated

- Final desktop automated test suite: 107/107 tests passed.
- Configuration and receiver imports on the physical Pico.
- Live target RuuviTag reception and RAWv2 decoding.
- FIFO ordering and packet ownership behavior.
- Deliberate queue overflow and subsequent recovery.
- Repeated receiver startup and shutdown.
- Bluetooth lifecycle fault handling.
- IRQ handler reference cleanup.
- Five-minute final hardware regression.
- Three additional receiver restart regression cycles.

The 30-minute endurance test, performed before the final
lifecycle and IRQ cleanup refinements, recorded:

- 51,357 BLE advertisements.
- 2,524 RAWv2 advertisements.
- 1,276 target packets, all successfully decoded.
- 695 new measurements.
- 581 consecutive duplicate measurements.
- Six missing measurement sequence values.
- Approximately 99.14 percent observed sequence coverage.
- Zero queue overflows, scan errors or decode errors.
- Maximum queue occupancy of two out of 16 packets.

The cause of the missing measurement sequence values was
not independently established.

The final receiver regression tests recorded:

- 10,163 BLE advertisements.
- 231 target packets, all successfully decoded.
- 128 new measurements.
- 103 consecutive duplicate measurements.
- Zero queue overflows, scan errors or decode errors.
- Maximum queue occupancy of one out of 16 packets.
- Identical sampled heap measurements across three
  restart cycles.
- An observed increase of 1,536 bytes in free heap after
  deleting the stopped receiver object.

A separate post-test runtime check confirmed inactive
Bluetooth, an empty Pico filesystem and 426,880 bytes
of free MicroPython heap.

These observations support successful resource cleanup
under the tested conditions but do not establish the
absence of all possible memory leaks.

#### Documentation

- Documented production BLE receiver functionality.
- Documented local sensor configuration requirements.
- Documented receiver defaults and automated test execution.
- Recorded endurance and final regression test results
  separately.
- Retained historical preliminary hardware and live sensor
  validation results.
- Clarified remaining application development and
  validation requirements.

The dedicated RuuviTag MAC address remains excluded
from the public repository.

The production BLE receiver is complete as an individual
application component. Full standalone application
integration, outdoor reception range validation and
long-term system reliability testing remain pending.

### Earlier Development History

#### Added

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

#### Hardware

- Raspberry Pi Pico 2 WH.
- Pimoroni Pico Display Pack 2.0.
- Grove DHT22 / AM2302 sensor.
- Modified GPIO headers for simultaneous display and sensor use.
- Dedicated 3.3 V power branch for the DHT22 sensor.

#### Validated - 2026-12-14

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

#### Diagnostic Validation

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

#### RAWv2 Decoder Validation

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
identification have subsequently passed preliminary
validation using temporary development scripts.

#### Live RuuviTag Validation - 2026-12-15

- Activated the dedicated RuuviTag and named it Pico Outdoor
  in the Ruuvi Station application.
- Confirmed the RAWv2 data format and sensor identity.
- Validated matching BLE and embedded RAWv2 MAC addresses.
- Completed a 30-second targeted passive BLE scan.
- Completed two 60-second live measurement decoding tests.
- Validated sensor-specific filtering and duplicate detection.
- Compared decoded measurements with Ruuvi Station.
- Verified Bluetooth shutdown and an empty Pico filesystem.

Targeted 30-second scan:

| Parameter | Result |
|---|---:|
| Total BLE advertisements | 1229 |
| Ruuvi RAWv2 advertisements | 40 |
| Target sensor advertisements | 23 |
| Other Ruuvi advertisements | 17 |
| Target address mismatches | 0 |
| Minimum RSSI | -76 dBm |
| Maximum RSSI | -53 dBm |
| Initial free heap | 424096 bytes |
| Final free heap | 424048 bytes |
| Heap reduction | 48 bytes |
| Result | PASS |

Live decoding validation:

| Parameter | Test 1 | Test 2 |
|---|---:|---:|
| Duration | 60 seconds | 60 seconds |
| Total BLE advertisements | 2670 | 2604 |
| Ruuvi RAWv2 advertisements | 78 | 118 |
| Target sensor advertisements | 37 | 80 |
| Other Ruuvi advertisements | 41 | 38 |
| Successfully decoded packets | 37 | 80 |
| Unique measurements | 22 | 24 |
| Duplicate measurements | 15 | 56 |
| Decoding errors | 0 | 0 |
| Target address mismatches | 0 | 0 |
| Observed buffer overwrites | 0 | 0 |
| Missing sequence numbers within observed sequences | 0 | 0 |
| Result | PASS | PASS |

Both live decoding tests produced identical sampled
heap observations:

- Initial free heap: 415312 bytes.
- Minimum sampled free heap: 414912 bytes.
- Final free heap: 415008 bytes.
- Maximum sampled reduction: 400 bytes.
- Final heap reduction: 304 bytes.

The Ruuvi Station comparison confirmed consistency
of the decoded environmental measurements and battery
voltage within the limitations of measurement timing
and display precision.

The sensor was intentionally located indoors near
the Pico during validation.

These results represent preliminary live validation,
not completed production receiver integration or
long-term reliability testing.

The physical sensor MAC address is excluded from
the public documentation.

#### Display Power-Saving Requirements

- Defined a five-minute display inactivity timeout.
- Defined display wake-up using any of the four physical
  buttons: A, B, X or Y.
- Defined a renewed five-minute timeout after button
  interaction.
- Required uninterrupted sensor acquisition while the
  display is blanked.
- Identified backlight shutdown as the initial
  implementation approach.

These requirements have not yet been implemented
or validated on the physical display.

#### Changed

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

#### Known Issues

- The DHT22 power connector requires improved mechanical retention
  before final enclosure assembly.

#### Pending

- Integration of the validated production BLE receiver into
  the complete standalone application.
- RuuviTag signal loss and recovery validation.
- Outdoor BLE reception range testing.
- Sensor measurement validation and freshness monitoring.
- Production application development.
- Production display layout and navigation.
- Five-minute display inactivity timeout and button wake-up.
- Display power-saving implementation and validation.
- Button and RGB status LED validation.
- Automatic startup and power-cycle recovery testing.
- Standalone USB power supply validation.
- Power consumption measurements.
- Long-term stability testing.
- Permanent mechanical connector retention.
- Final enclosure validation.
