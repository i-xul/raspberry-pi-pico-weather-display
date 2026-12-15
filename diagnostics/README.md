# Hardware and Software Diagnostics

This directory contains standalone diagnostic scripts for validating the
Raspberry Pi Pico 2 W weather display hardware, MicroPython runtime
and application software components.

The scripts are intended for development, hardware verification,
troubleshooting, and regression testing. They are not part of the
production application.

The repository contains seven hardware diagnostic scripts and
one independent RAWv2 decoder diagnostic.

Additional targeted BLE reception and live decoding tests were
performed using temporary development scripts on 2026-12-15.

Their results are documented separately from the reusable
diagnostic script inventory.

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
| `ruuvi_decoder_test.py` | RAWv2 functional validation and repeated decoding with heap monitoring | A few seconds |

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

### 8. RAWv2 Decoder Software Validation

~~~powershell
python -m mpremote connect COM3 mount src run diagnostics/ruuvi_decoder_test.py
~~~

Checks:

- Compatibility of the application decoder with MicroPython.
- Fifteen functional protocol decoding test cases.
- Unavailable measurement sentinel handling.
- Invalid payload and input type handling.
- One thousand repeated payload decodes.
- Sampled heap behavior.
- Execution without persistent application installation.

Acceptance criteria:

- All 15 functional test cases pass.
- All 1000 repeated decoding iterations complete.
- All repeated decoding assertions pass.
- No unexpected exceptions.

Heap observations are evaluated separately.

See [RAWv2 Decoder Diagnostic](#rawv2-decoder-diagnostic)
for detailed execution instructions and recorded results.

## Recorded Validation Results

All seven hardware diagnostic scripts were successfully executed on the
physical development hardware.

The independent RAWv2 decoder diagnostic was subsequently executed
successfully on the same development platform.

All eight reusable diagnostic scripts have therefore passed their
respective functional validation.

| Diagnostic | Recorded result | Status |
| --- | --- | --- |
| Firmware | 6 of 6 required modules imported | PASS |
| Display | 320 x 240, five colors and text verified | PASS |
| DHT22 | 10 of 10 successful measurements | PASS |
| BLE | 379 advertisements received in 10 seconds | PASS |
| Ruuvi RAWv2 | 20 matching advertisements in 30 seconds | PASS |
| DHT22 and display | 10 of 10 successful measurements, display verified | PASS |
| Full integration | 60 of 60 successful measurements, 5585 BLE advertisements and 216 RAWv2 advertisements | PASS |
| RAWv2 decoder | 15 of 15 functional tests and 1000 of 1000 repeated decodes | PASS |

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

The additional RAWv2 software diagnostic has also passed
all 15 functional tests and 1000 repeated payload decodes.

Its execution method and recorded results are documented
in the [RAWv2 Decoder Diagnostic](#rawv2-decoder-diagnostic)
section below.

## Runtime Behavior

The scripts are executed using mpremote run and are not installed
as persistent application files on the Pico.

The RAWv2 decoder diagnostic additionally uses mpremote mount
to access the application decoder from the development computer.

The temporary live decoding tests used the same mount-based
approach without installing persistent application files.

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

The reusable diagnostics establish preliminary hardware functionality,
short-duration integration behavior and independent RAWv2 decoder
functionality.

The original hardware scanning diagnostics detect RAWv2 advertisement
structure without decoding measurements or filtering a configured
sensor identity.

Independent decoder functionality is validated separately by
ruuvi_decoder_test.py.

The dedicated RuuviTag was activated on 2026-12-15.

Additional temporary tests subsequently demonstrated live RAWv2
decoding, target sensor identity filtering and duplicate sequence
detection.

See [Preliminary Live RuuviTag Diagnostics](#preliminary-live-ruuvitag-diagnostics)
for the scope and limitations of these additional tests.

The completed diagnostics do not establish:

- Long-term stability.
- Calibrated sensor accuracy.
- Production BLE receiver reliability.
- Lossless packet transfer between callback and application.
- Outdoor reception range.
- Complete production measurement sequence handling.
- Sensor freshness and stale-data handling.
- Automatic production application startup.
- Power consumption.
- Display inactivity power saving.
- Button-triggered display wake-up.
- Button or RGB status LED functionality.
- Final enclosure suitability.

BLE advertisement counts represent received packets, not unique
devices or unique sensor measurements.

See [Testing](../docs/testing.md) for the broader validation plan
and historical test results.

## RAWv2 Decoder Diagnostic

Script:

[ruuvi_decoder_test.py](ruuvi_decoder_test.py)

### Purpose

Validate the actual application RAWv2 decoder under
MicroPython on the Raspberry Pi Pico 2 WH.

Unlike the earlier hardware diagnostics, this script
focuses on software compatibility, protocol decoding,
functional correctness and sampled heap stability.

The diagnostic imports the application decoder from:

[../src/ruuvi_decoder.py](../src/ruuvi_decoder.py)

It does not maintain a separate decoder implementation.

### Requirements

- Raspberry Pi Pico 2 WH.
- Compatible Pimoroni MicroPython firmware.
- USB connection to the development computer.
- Python and mpremote installed on the development computer.
- Local project repository containing the decoder source.

The display, DHT22 sensor and active RuuviTag are not
required for this diagnostic.

Bluetooth scanning and display rendering are not
initialized during the test.

### Execution

Run the following command from the repository root:

~~~powershell
python -m mpremote connect COM3 mount src run diagnostics/ruuvi_decoder_test.py
~~~

Replace COM3 with the appropriate serial port if required.

The mpremote mount operation temporarily exposes the
local src directory at /remote on the Pico.

This allows the diagnostic to import the actual decoder
without installing persistent application files.

### Functional Test Coverage

The diagnostic executes 15 functional test cases:

1. Protocol constants.
2. Valid RAWv2 payload.
3. Maximum encoded values.
4. Minimum encoded values.
5. Unavailable measurement values.
6. Anonymized balcony measurement.
7. Negative temperature.
8. Unavailable temperature only.
9. Unavailable battery voltage only.
10. Unavailable transmit power only.
11. Empty payload.
12. Short payload.
13. Long payload.
14. Unsupported data format.
15. Invalid payload types.

Floating-point comparisons use an absolute tolerance
of 0.00005 in the corresponding field units.

Integer fields and MAC address strings are compared
against their expected values.

### Repeated Decoding Test

After successful functional validation, the diagnostic
decodes a valid RAWv2 payload 1000 times.

The decoded temperature and measurement sequence number
are checked during every iteration.

Garbage collection and free heap measurements are
performed at intervals of 100 decodes.

The diagnostic reports:

- Free heap before and after decoder import.
- Functional test pass and failure counts.
- Completed repeated decoding iterations.
- Total repeated decoding test duration.
- Initial, minimum sampled and final free heap.
- Maximum sampled and final heap reduction.

### Acceptance Criteria

Functional acceptance requires:

- All 15 functional test cases pass.
- No failed functional tests.
- All 1000 repeated decoding iterations complete.
- No unexpected exceptions.
- All repeated decoding assertions pass.

Heap measurements are evaluated separately.

The diagnostic reports sampled heap behavior but does
not enforce a numerical heap reduction threshold.

### Recorded Validation Results

| Parameter | Recorded result |
|---|---:|
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Functional tests passed | 15/15 |
| Functional tests failed | 0 |
| Repeated decodes | 1000/1000 |
| Repeated decoding test duration | 1678 ms |
| Free heap before decoder import | 415312 bytes |
| Free heap after decoder import | 413552 bytes |
| Observed import heap reduction | 1760 bytes |
| Initial free heap during repeated decoding | 412464 bytes |
| Minimum sampled free heap | 412464 bytes |
| Final free heap | 412464 bytes |
| Maximum sampled heap reduction | 0 bytes |
| Final heap reduction | 0 bytes |
| Persistent filesystem entries after testing | 0 |
| Result | PASS |

All recorded heap checkpoints remained unchanged
during the repeated decoding test.

### Filesystem Verification

After completing the diagnostic, verify that no
persistent application files were installed:

~~~powershell
python -m mpremote connect COM3 exec "import os; print('Filesystem:', os.listdir()); assert not os.listdir(), 'Unexpected persistent files'"
~~~

Expected result on the empty development Pico:

~~~text
Filesystem: []
~~~

This verification assumes an initially empty Pico
filesystem. It is not intended for a Pico with an
existing installed application.

### Interpretation and Limitations

The execution time includes decoder execution,
test assertions, garbage collection and diagnostic
output.

The import heap observation may include allocations
associated with the mount-based runtime environment.

Heap measurements are sampled after garbage collection
and do not represent transient peak allocation.

The recorded results establish functional decoder
compatibility and sampled heap stability during
this specific test.

They do not establish long-term memory leak absence,
live BLE reception reliability or complete production
application stability.

The independent decoder diagnostic does not receive
live Bluetooth advertisements.

Preliminary live reception was validated separately
using temporary development scripts, as documented in
[Preliminary Live RuuviTag Diagnostics](#preliminary-live-ruuvitag-diagnostics).

### Related Desktop Unit Tests

The corresponding desktop Python unit tests are
available at:

[../tests/test_ruuvi_decoder.py](../tests/test_ruuvi_decoder.py)

Execute them from the repository root:

~~~powershell
python -m unittest discover -s tests -p "test_ruuvi_decoder.py" -v
~~~

Recorded result: 15/15 passed.

### References

- [Official Ruuvi RAWv2 specification and test vectors](https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2)
- [Original weather dashboard project](https://github.com/i-xul/raspberry-pi-zero-weather-dashboard)
- [Hardware and software validation](../docs/testing.md)
- [Application architecture](../docs/architecture.md)

## Preliminary Live RuuviTag Diagnostics

Validation date: 2026-12-15.

The dedicated RuuviTag intended for the outdoor sensor
was activated and named Pico Outdoor in Ruuvi Station.

During these tests, the sensor was located indoors
near the Pico.

Three temporary diagnostic runs were performed:

1. A 30-second targeted BLE reception test.
2. A 60-second live RAWv2 decoding test.
3. A second 60-second live RAWv2 decoding test.

These temporary scripts are not part of the reusable
diagnostic script inventory.

### Live Diagnostic Method

The temporary diagnostics used:

- Passive Bluetooth LE scanning.
- A scan interval and window of 30 milliseconds.
- Ruuvi manufacturer identifier 0x0499.
- RAWv2 data format 5.
- RAWv2 payload length of 24 bytes.
- Configured target BLE address filtering.
- Embedded RAWv2 MAC address verification.

The two live decoding tests additionally used:

- The implemented application RAWv2 decoder.
- An owned copy of the accepted payload.
- Single pending-packet storage.
- Measurement decoding outside the BLE callback.
- Duplicate detection using measurement sequence numbers.
- Periodic garbage collection and heap monitoring.

The actual dedicated sensor MAC address is intentionally
excluded from public documentation.

### Recorded Live Diagnostic Results

| Parameter | Targeted scan | Live test 1 | Live test 2 |
|---|---:|---:|---:|
| Configured scan duration (s) | 30 | 60 | 60 |
| BLE advertisements received | 1229 | 2670 | 2604 |
| Ruuvi RAWv2 advertisements | 40 | 78 | 118 |
| Target advertisements | 23 | 37 | 80 |
| Other Ruuvi advertisements | 17 | 41 | 38 |
| Successfully decoded packets | Not applicable | 37 | 80 |
| New measurements | Not applicable | 22 | 24 |
| Duplicate measurements | Not applicable | 15 | 56 |
| Reported decoding errors | Not applicable | 0 | 0 |
| Reported target address mismatches | 0 | 0 | 0 |
| Reported pending-packet overwrites | Not applicable | 0 | 0 |
| Scan completed | Yes | Yes | Yes |
| Bluetooth active after cleanup | No | No | No |

Across the two live decoding tests:

- 117 target packets were successfully decoded.
- 46 measurements were classified as new.
- 71 measurements were classified as duplicates.
- 79 advertisements from other Ruuvi sensors were excluded.
- No decoding errors were reported.
- No unavailable measurement sequence numbers were reported.

New measurement sequence numbers were contiguous
within each individual live decoding test.

The two tests were separate observation periods.

Their results do not establish uninterrupted reception
between the test runs.

### Live Diagnostic Heap Observations

| Parameter | Targeted scan | Live test 1 | Live test 2 |
|---|---:|---:|---:|
| Initial free heap (B) | 424096 | 415312 | 415312 |
| Minimum sampled free heap (B) | Not recorded | 414912 | 414912 |
| Final free heap (B) | 424048 | 415008 | 415008 |
| Maximum sampled reduction (B) | Not recorded | 400 | 400 |
| Final heap reduction (B) | 48 | 304 | 304 |

Both live decoding tests produced identical recorded
heap observations.

The display framebuffer and DHT22 acquisition were
not initialized during these tests.

The recorded heap values therefore do not represent
the memory footprint of the complete production application.

### Ruuvi Station Comparison

Measurements received by the Pico were compared with
Ruuvi Station observations during the second live test.

The comparison supported the plausibility and consistency
of the decoded temperature, humidity, pressure and
additional RAWv2 fields.

The available observations do not establish an exact
packet-by-packet comparison for every displayed field.

RSSI values may differ between independent receivers.

The comparison does not establish calibrated measurement
accuracy.

### Runtime Cleanup

All three temporary diagnostic runs completed successfully.

After testing:

- Bluetooth was inactive.
- The Pico root filesystem remained empty.
- No persistent application files were installed.
- Temporary development scripts were removed.
- The reusable diagnostic scripts remained unchanged.

### Live Diagnostic Limitations

These tests establish preliminary live reception,
target sensor filtering and functional RAWv2 decoding.

They do not establish:

- Long-term reception reliability.
- Outdoor reception range.
- Complete malformed advertisement handling.
- Safe packet ownership transfer under all callback interleavings.
- Lossless packet reception or processing.
- Production sequence wraparound and restart handling.
- Complete measurement validation and freshness monitoring.
- Concurrent live decoding, DHT22 acquisition and display rendering.

The temporary single pending-packet implementation may
lose a packet if a callback updates the pending value
between application-side retrieval and clearing.

Zero reported overwrites must not be interpreted as
proof of lossless packet handling.

The production receiver requires a separately designed
and validated packet transfer mechanism.

### Live Diagnostic Conclusion

| Validation area | Result |
|---|---|
| Dedicated RuuviTag activation and identification | PASS |
| Preliminary targeted BLE reception | PASS |
| Preliminary live RAWv2 decoding | PASS |
| Preliminary sensor identity filtering | PASS |
| Preliminary duplicate sequence detection | PASS |
| Runtime cleanup | PASS |
| Production BLE receiver | Pending |
| Long-term and outdoor reception validation | Pending |

Detailed test results are maintained in
[Live RuuviTag Validation](../docs/testing.md#live-ruuvitag-validation).

Production receiver requirements are documented in
[Application Architecture](../docs/architecture.md).

## Planned Display Power-Saving Diagnostics

Future diagnostics must verify the five-minute display
inactivity timeout and wake-up using any of the four
physical buttons: A, B, X and Y.

The planned functionality must preserve continuous
BLE reception, DHT22 acquisition and sensor freshness
evaluation while the display is blanked.

Physical current consumption measurements will be
required to quantify the power-saving benefit.

These diagnostics have not yet been implemented or executed.

See [Planned Display Power-Saving Validation](../docs/testing.md#planned-display-power-saving-validation)
for acceptance tests T26, T27 and T28.
