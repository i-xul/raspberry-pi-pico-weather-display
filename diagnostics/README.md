# Hardware Diagnostics

This directory contains standalone diagnostic scripts for validating the
Raspberry Pi Pico 2 W weather display hardware and MicroPython runtime.

The scripts are intended for development, hardware verification,
troubleshooting, and regression testing. They are not part of the
production application.

## Requirements

- Raspberry Pi Pico 2 W or Pico 2 WH
- Pimoroni Pico Display Pack 2.0
- Compatible Pimoroni MicroPython firmware
- Grove DHT22 / AM2302 temperature and humidity sensor
- DHT22 data connection on GPIO 2
- USB data cable
- Python and mpremote on the development computer
- Nearby BLE advertising devices for Bluetooth tests
- A nearby Ruuvi RAWv2 advertising device for Ruuvi tests

See [Installation](../docs/installation.md),
[Hardware](../docs/hardware.md), and
[Wiring](../docs/wiring.md) for additional information.

## Diagnostic Scripts

| Script | Purpose | Approximate duration |
| --- | --- | --- |
| `firmware_check.py` | Firmware, module imports, heap and filesystem inspection | Under 5 seconds |
| `display_test.py` | Display initialization, resolution, colors and text rendering | 5-10 seconds |
| `dht22_test.py` | Independent DHT22 measurements and range validation | 50 seconds |
| `ble_scan.py` | Bluetooth initialization and passive advertisement scanning | 10 seconds |
| `ruuvi_scan.py` | Ruuvi RAWv2 advertisement detection | 30 seconds |
| `dht22_display_test.py` | Simultaneous sensor measurements and display rendering | 50 seconds |
| `integration_test.py` | Concurrent DHT22, display, BLE and RAWv2 detection | 5 minutes |

## Connecting the Device

Run the following command from the repository root:

~~~powershell
python -m mpremote connect list
~~~

Identify the serial port assigned to the Pico.

The development environment used COM3 during validation.
Replace COM3 with the appropriate port on other computers.

Close any other application using the Pico serial connection
before running a diagnostic script.

## Recommended Test Order

Run each diagnostic separately and inspect its output before
continuing to the next test.

### 1. Firmware and Runtime

~~~powershell
python -m mpremote connect COM3 run diagnostics/firmware_check.py
~~~

Checks:

- MicroPython firmware and platform information.
- Availability of required runtime modules.
- Free and allocated MicroPython heap.
- Root filesystem contents.

Required modules:

- bluetooth
- picographics
- dht
- machine
- gc
- time

Acceptance criterion: all six required modules import successfully.

### 2. Display

~~~powershell
python -m mpremote connect COM3 run diagnostics/display_test.py
~~~

Checks:

- PicoGraphics initialization.
- 320 x 240 display resolution.
- RGB565 framebuffer operation.
- Backlight control.
- Red, green, blue, white and black test screens.
- Text rendering.
- Observed heap consumption.

Acceptance criteria:

- Correct display resolution.
- All five test colors visible.
- Final DISPLAY OK screen visible.
- No rendering exceptions.

Physical inspection of the display is required.

### 3. DHT22

~~~powershell
python -m mpremote connect COM3 run diagnostics/dht22_test.py
~~~

Checks:

- DHT22 communication on GPIO 2.
- Ten measurements at five-second intervals.
- Temperature and humidity range validation.
- Measurement error handling.
- Heap stability during the test.

Acceptance criteria:

- Ten successful measurements.
- Zero failed measurements.
- Temperature within -40 to 80 degrees Celsius.
- Relative humidity within 0 to 100 percent.

This test does not establish calibrated measurement accuracy.

### 4. Bluetooth LE

~~~powershell
python -m mpremote connect COM3 run diagnostics/ble_scan.py
~~~

Checks:

- Bluetooth activation.
- Ten-second passive BLE scan.
- Advertisement reception.
- Minimum and maximum RSSI.
- Scan completion.
- Bluetooth deactivation.

Acceptance criteria:

- Successful Bluetooth activation.
- Successful scan completion.
- At least one received BLE advertisement.
- Bluetooth inactive after cleanup.

A scan without received advertisements is inconclusive.

### 5. Ruuvi RAWv2 Detection

~~~powershell
python -m mpremote connect COM3 run diagnostics/ruuvi_scan.py
~~~

Checks:

- Thirty-second passive BLE scan.
- Manufacturer-specific advertisement data.
- Ruuvi manufacturer identifier: 0x0499.
- RAWv2 data format: 5.
- RAWv2 payload length: 24 bytes.
- Received packet counts and RSSI.
- Bluetooth cleanup.

Acceptance criteria:

- Successful Bluetooth activation and scan completion.
- At least one matching Ruuvi RAWv2 advertisement.
- Bluetooth inactive after cleanup.

A scan without matching Ruuvi advertisements is inconclusive.

This diagnostic detects packet structure only. It does not decode
sensor measurements, identify a configured sensor, or validate
measurement accuracy.

### 6. DHT22 and Display Integration

~~~powershell
python -m mpremote connect COM3 run diagnostics/dht22_display_test.py
~~~

Checks:

- Simultaneous DHT22 measurements and display rendering.
- Temperature and humidity presentation.
- Sensor status and measurement counters.
- Free heap presentation.
- Ten measurement cycles.

Acceptance criteria:

- Ten successful measurements.
- Zero failed measurements.
- Successful display updates.
- Readable and correctly positioned display content.

Physical display verification is required.

<img src="../docs/images/dht22-display-test.jpg" width="600" alt="Successful DHT22 and display integration test showing ten completed measurements">

*Completed DHT22 and display integration test.*

### 7. Full System Integration

~~~powershell
python -m mpremote connect COM3 run diagnostics/integration_test.py
~~~

Checks:

- Continuous passive BLE scanning.
- Ruuvi RAWv2 advertisement detection.
- DHT22 measurements.
- Display rendering.
- Measurement error handling.
- Heap monitoring.
- Bluetooth cleanup.

The test performs 60 measurement cycles with a target interval
of five seconds.

Acceptance criteria:

- 60 successful DHT22 measurements.
- Zero failed DHT22 measurements.
- BLE advertisements received.
- Ruuvi RAWv2 advertisements detected.
- Successful display updates.
- Bluetooth inactive after cleanup.
- No crashes or unhandled exceptions.

Heap observations are recorded for comparison between test runs.

<img src="../docs/images/system-integration-test.jpg" width="600" alt="Full system integration test showing simultaneous sensor measurements and Bluetooth packet reception">

*Full system integration test in progress at measurement cycle 9 of 60.*

## Recorded Validation Results

All seven diagnostic scripts were successfully executed on the
physical development hardware.

| Diagnostic | Recorded result | Status |
| --- | --- | --- |
| Firmware | 6 of 6 required modules imported | PASS |
| Display | 320 x 240, five colors and text verified | PASS |
| DHT22 | 10 of 10 successful measurements | PASS |
| BLE | 379 advertisements received in 10 seconds | PASS |
| Ruuvi RAWv2 | 20 matching advertisements in 30 seconds | PASS |
| DHT22 and display | 10 of 10 successful measurements, display verified | PASS |
| Full integration | 60 of 60 successful measurements, 5585 BLE advertisements and 216 RAWv2 advertisements | PASS |

### Recorded Heap Observations

| Diagnostic | Initial free heap (B) | Final free heap (B) | Observed reduction (B) |
| --- | ---: | ---: | ---: |
| Firmware | Not recorded | 425728 | Not applicable |
| Display | 425792 | 271920 | 153872 |
| DHT22 | 424144 | 424000 | 144 |
| BLE | 424976 | 424912 | 64 |
| Ruuvi RAWv2 | 424288 | 424160 | 128 |
| DHT22 and display | 268928 | 268768 | 160 |
| Full integration | 267760 | 267712 | 48 |

The display test includes framebuffer allocation in its observed
heap reduction. Its theoretical RGB565 framebuffer size is
153600 bytes.

The initial heap values represent different initialization stages
depending on the diagnostic script.

These measurements describe MicroPython heap availability, not
the complete physical SRAM or native driver memory consumption.

### Full Integration Test Summary

| Parameter | Recorded value |
| --- | ---: |
| Measurement cycles | 60 |
| Successful DHT22 measurements | 60 |
| Failed DHT22 measurements | 0 |
| DHT22 success rate | 100 percent |
| Measurement phase duration | 300.0 seconds |
| BLE advertisements received | 5585 |
| Ruuvi RAWv2 advertisements detected | 216 |
| Latest Ruuvi RSSI | -73 dBm |
| Initial free heap | 267760 bytes |
| Minimum observed free heap | 267632 bytes |
| Final free heap | 267712 bytes |
| Maximum observed heap reduction | 128 bytes |
| Final observed heap reduction | 48 bytes |
| Bluetooth active after cleanup | No |

The free heap remained at 267632 bytes at every reported
measurement checkpoint.

## Runtime Behavior

The scripts are executed using mpremote run and are not installed
as persistent application files on the Pico.

A power cycle does not automatically restart these diagnostics.

The display is not initialized by the firmware, standalone DHT22,
BLE or Ruuvi scanning diagnostics. A blank display is therefore
expected when these scripts are executed.

The Bluetooth diagnostics use passive scanning without pairing
or connecting to nearby devices.

No Wi-Fi connection, external server, MQTT broker, or internet
connection is required during diagnostic execution.

## Troubleshooting

| Symptom | Suggested check |
| --- | --- |
| Pico serial port not found | Check USB data cable and run mpremote connect list |
| Serial port busy | Close other serial terminals and development sessions |
| Module import fails | Verify the installed Pimoroni MicroPython firmware |
| Display remains blank during display test | Check display seating, firmware and backlight |
| Display remains blank during a non-display test | Expected behavior |
| DHT22 timeout | Check GPIO 2, power, ground and connector retention |
| No BLE advertisements | Verify that nearby BLE devices are advertising |
| No RAWv2 advertisements | Verify that a nearby Ruuvi device is broadcasting RAWv2 |
| Unexpected heap reduction | Repeat the test under comparable conditions |

## Limitations

These diagnostics establish preliminary hardware functionality
and short-duration integration behavior.

They do not establish:

- Long-term stability.
- Calibrated sensor accuracy.
- Complete Ruuvi RAWv2 decoding.
- Dedicated RuuviTag identity or MAC filtering.
- Sensor freshness and stale-data handling.
- Automatic production application startup.
- Power consumption.
- Button or RGB status LED functionality.
- Final enclosure suitability.

BLE advertisement counts represent received packets, not unique
devices or unique sensor measurements.

The dedicated RuuviTag intended for the production application
has not yet been activated.

See [Testing](../docs/testing.md) for the broader validation plan
and historical test results.
