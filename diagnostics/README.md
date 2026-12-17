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

The production BLE receiver was subsequently implemented and
validated on 2026-12-15 and 2026-12-16.

Production receiver validation included desktop unit tests,
MicroPython compatibility checks, physical reception tests,
queue saturation, restart testing, endurance testing and
Bluetooth IRQ resource cleanup diagnostics.

These results are documented separately from the eight reusable
diagnostic scripts. Temporary development scripts are not part
of the permanent diagnostic script inventory.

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

The temporary live decoding tests and subsequent production
receiver diagnostics used the same mount-based approach
without installing persistent application files.

Production receiver diagnostics imported the actual application
modules from the local src directory, including the private
local sensor configuration when live reception was required.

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
| Production receiver import fails | Verify firmware compatibility and mount the src directory |
| Local sensor configuration is missing | Create src/config_local.py using src/config_example.py |
| BLE advertisements received but no target packets | Verify the configured sensor identity and RAWv2 broadcasting |
| Target packets received but no new measurements | Inspect duplicate and unavailable sequence counters |
| Queue overflow increases | Inspect application polling frequency and processing delays |
| Scan errors increase | Inspect receiver lifecycle and Bluetooth ownership |
| Bluetooth remains active after shutdown | Inspect cleanup errors before attempting another start |
| Receiver memory remains allocated after deletion | Verify successful Bluetooth deactivation and IRQ handler detachment |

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

Subsequent production receiver diagnostics established bounded
queue operation, functional sequence handling, live reception,
controlled restart behavior and IRQ resource cleanup under
the documented test conditions.

See [Production BLE Receiver Diagnostics](#production-ble-receiver-diagnostics)
for the additional validation results.

The completed diagnostics do not establish:

- Unrestricted long-term or continuous deployment stability.
- Calibrated sensor accuracy.
- Production receiver reliability under all operating conditions.
- Lossless radio reception or packet transfer under all conditions.
- Outdoor reception range.
- Complete application-level measurement sequence handling.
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
- Integrate production measurement validation with sensor state
  management and freshness monitoring.
- Concurrent live decoding, DHT22 acquisition and display rendering.

The temporary single pending-packet implementation may
lose a packet if a callback updates the pending value
between application-side retrieval and clearing.

Zero reported overwrites must not be interpreted as
proof of lossless packet handling.

At the time of these preliminary tests, the production receiver
required a separately designed and validated packet transfer
mechanism.

A bounded FIFO queue was subsequently implemented in the
production receiver and validated separately. The preliminary
single pending-packet implementation remains documented as
historical development evidence.

### Live Diagnostic Conclusion

| Validation area | Result |
|---|---|
| Dedicated RuuviTag activation and identification | PASS |
| Preliminary targeted BLE reception | PASS |
| Preliminary live RAWv2 decoding | PASS |
| Preliminary sensor identity filtering | PASS |
| Preliminary duplicate sequence detection | PASS |
| Runtime cleanup | PASS |
| Production BLE receiver | Pending at the time of these preliminary tests |
| Long-term and outdoor reception validation | Pending |

The production receiver subsequently passed its dedicated
validation phase. These preliminary results remain separate
from the production receiver results below.

Detailed test results are maintained in
[Live RuuviTag Validation](../docs/testing.md#live-ruuvitag-validation).

Production receiver requirements are documented in
[Application Architecture](../docs/architecture.md).

## Production BLE Receiver Diagnostics

Validation dates: 2026-12-15 and 2026-12-16.

The production receiver was validated independently of the
complete weather display application.

The diagnostics exercised the actual application implementation:

- [BLE receiver](../src/ble_receiver.py)
- [RAWv2 decoder](../src/ruuvi_decoder.py)
- [Receiver configuration](../src/config.py)
- [Example local configuration](../src/config_example.py)

The production receiver replaces the preliminary single
pending-packet mechanism with a bounded FIFO queue.

The eight reusable diagnostic scripts remain unchanged.
Additional physical receiver tests were executed using temporary
development scripts and are not distributed as permanent
diagnostic scripts.

Detailed acceptance results and development history are maintained
in [Testing](../docs/testing.md).

### Production Receiver Diagnostic Configuration

| Parameter | Value |
|---|---|
| Hardware | Raspberry Pi Pico 2 WH |
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Development serial port | COM3 |
| Scan mode | Continuous passive scanning |
| Scan interval | 30000 microseconds |
| Scan window | 30000 microseconds |
| Default queue capacity | 16 packets |
| Normal diagnostic polling interval | 50 milliseconds |
| Sensor location | Indoors near the Pico |
| Display initialized | No |
| DHT22 acquisition initialized | No |
| Persistent application installation | No |

The dedicated RuuviTag was selected using its private local
configuration. Both the BLE advertiser address and embedded
RAWv2 MAC address were checked by the production classifier.

Address filtering identifies the configured sensor but does
not provide cryptographic authentication.

### Desktop Regression Tests

Run the complete desktop unit test suite from the repository root:

~~~powershell
python -m unittest discover -s tests -v
~~~

Individual receiver tests can be executed using:

~~~powershell
python -m unittest discover -s tests -p "test_ble_receiver.py" -v
~~~

| Test group | Tests passed |
|---|---:|
| RAWv2 decoder | 15/15 |
| Configuration | 15/15 |
| Advertisement classifier | 22/22 |
| Packet queue | 15/15 |
| Receiver behavior | 22/22 |
| Receiver edge cases | 6/6 |
| Lifecycle failure handling | 6/6 |
| IRQ resource management | 6/6 |
| Total | 107/107 |

The desktop tests use synthetic advertisements and simulated
Bluetooth interfaces.

They validate functional behavior and controlled failure paths,
but do not independently establish physical radio reliability.

### MicroPython Compatibility Diagnostics

The initial physical compatibility test identified a runtime
difference between desktop Python and the installed MicroPython
firmware.

The __package__ global was not defined in the tested direct
module import environment.

The initial compatibility test therefore produced a NameError
during local configuration loading.

The affected package checks in config.py and ble_receiver.py
were changed to use globals().get("__package__").

The subsequent compatibility tests passed:

- Configuration module import.
- MAC address parsing.
- Private target configuration loading.
- RAWv2 decoder import.
- Production BLE receiver import.
- Queue initialization and packet round-trip.
- Receiver initialization and initial statistics.

| Heap checkpoint | Free heap (B) |
|---|---:|
| Before application imports | 418112 |
| After application imports | 408016 |
| Before receiver construction | 408000 |
| After receiver construction | 406304 |
| Final compatibility checkpoint | 407952 |

The observed receiver construction reduction was 1696 bytes.

This is an observed MicroPython heap difference, not a complete
measurement of native Bluetooth memory consumption.

The initial compatibility failure remains part of the recorded
development history.

### Physical Reception and Queue Diagnostics

The production receiver was exercised with live advertisements
from the dedicated RuuviTag and other nearby BLE devices.

| Diagnostic | BLE advertisements | Target packets | Decoded packets | New measurements | Duplicates | Queue overflows |
|---|---:|---:|---:|---:|---:|---:|
| Initial 10-second reception | 223 | 8 | 8 | 5 | 3 | 0 |
| 60-second reception | 1469 | 42 | 42 | 23 | 19 | 0 |
| Queue saturation and recovery | 895 | 29 | 24 | 14 | 10 | 5 |
| Five restart cycles | 1772 | 55 | 55 | 31 | 24 | 0 |

All four diagnostic groups passed their acceptance criteria.

The five queue overflows were deliberately induced during the
queue saturation test. They were not unexpected receiver errors.

During normal polling, the queue high-water mark was one packet
in these reception and restart tests.

### Queue Saturation and Recovery

The queue uses 16 usable packet positions by default.

Synthetic tests verified FIFO ordering, payload ownership,
RSSI preservation, timestamp preservation and rejection of
new packets when the queue was full.

During physical saturation testing, application polling was
temporarily suspended while Bluetooth reception continued.

| Saturation checkpoint | Recorded value |
|---|---:|
| Target packets offered during fill phase | 21 |
| Queue depth at saturation | 16 |
| Deliberately rejected packets | 5 |
| Queue high-water mark | 16 |
| Buffered packets decoded during drain | 16 |
| New measurements during drain | 9 |
| New measurements during recovery | 5 |
| Additional recovery overflows | 0 |
| Final queue depth | 0 |

The receiver recovered after polling resumed without requiring
a queue reset or Bluetooth restart.

The synthetic tests establish exact FIFO preservation for the
supplied test packets. The physical test establishes observed
saturation and recovery behavior, not independent identification
of every received radio packet.

### Receiver Restart Diagnostics

Five restart cycles were executed using the same receiver
instance.

Each cycle included approximately 15 seconds of reception
followed by an inactive interval.

The tests verified:

- Successful receiver startup and shutdown.
- Repeated start and stop behavior.
- Session statistics reset on restart.
- Queue reset on a new session.
- Continued availability of queued packets after shutdown.
- Successful reception of new measurements after restart.
- Bluetooth inactivity after shutdown.
- No unexpected errors or queue overflows.

All five cycles passed.

Each post-cycle garbage-collected heap checkpoint was 404960 bytes.

The initial checkpoint was 405088 bytes. Deleting the receiver
produced a subsequent checkpoint of 404944 bytes.

These observations motivated additional investigation of
receiver object lifetime and Bluetooth IRQ handler ownership.

### Thirty-Minute Endurance Diagnostic

A continuous 30-minute receiver test was performed before the
subsequent lifecycle and IRQ resource management corrections.

The diagnostic used normal 50-millisecond polling, periodic
garbage collection and approximately one-minute status reports.

| Parameter | Recorded value |
|---|---:|
| Actual duration | 1800037 ms |
| BLE advertisements | 51357 |
| RAWv2 advertisements | 2524 |
| Target packets | 1276 |
| Other Ruuvi packets | 1248 |
| Ignored advertisements | 48833 |
| Successfully decoded packets | 1276 |
| New measurements | 695 |
| Duplicate measurements | 581 |
| Queue overflows | 0 |
| Queue high-water mark | 2 |
| Final queue depth | 0 |
| Reported scan errors | 0 |
| Reported decoding errors | 0 |
| Reported malformed packets | 0 |
| Reported address mismatches | 0 |
| Unavailable sequences | 0 |

All 29 completed periodic reporting windows contained new
measurements. The final partial reporting interval also
contained new measurements.

The observed sequence range was 3870 through 4570, representing
701 sequence positions.

Six intermediate sequence positions were not observed.

The observed sequence coverage was approximately 99.14 percent.
This does not establish the cause of the missing observations
or the underlying radio packet loss rate.

| Measurement interval statistic | Recorded value |
|---|---:|
| Observed intervals | 694 |
| Minimum | 1270 ms |
| Maximum | 5147 ms |
| Mean | 2592.17 ms |

| Heap checkpoint | Free heap (B) |
|---|---:|
| Initial | 403472 |
| After Bluetooth activation | 403344 |
| Minimum sampled after garbage collection | 402784 |
| Final | 402896 |
| Final observed reduction | 576 |

Result: PASS under the recorded endurance test conditions.

The test did not include display rendering or DHT22 acquisition.
It does not establish complete application endurance or prove
the absence of memory leaks.

### Lifecycle Failure Handling

Following endurance validation, additional desktop tests
examined receiver cleanup when Bluetooth operations fail.

The receiver cleanup implementation was strengthened to:

- Attempt Bluetooth deactivation even if scan cancellation fails.
- Verify that Bluetooth is inactive after deactivation.
- Count cleanup failures.
- Retain ownership when cleanup fails so shutdown can be retried.
- Preserve the original startup exception when cleanup also fails.

When both scan cancellation and deactivation fail during
shutdown, the deactivation failure takes precedence.

The corresponding simulated lifecycle failure tests passed.

Physical Bluetooth driver failures were not deliberately induced
on the development Pico.

### IRQ Handler Resource Investigation

Additional physical diagnostics investigated the lifetime of
receiver instances after Bluetooth shutdown.

Three groups of five cycles were performed:

| Group | Diagnostic operation | Observed net heap reduction (B) |
|---|---|---:|
| A | Construct, stop and delete without starting Bluetooth | 144 |
| B | Start, receive, stop and delete | 1552 |
| C | Start, receive, stop, explicitly detach IRQ handler and delete | 0 |

The released heap checkpoints remained stable within each group.

A separate explicit IRQ detachment operation increased the
observed free heap from 406288 to 407840 bytes.

The recovered heap difference was 1552 bytes.

These observations strongly supported retention of the latest
receiver instance through the registered bound IRQ handler.

They did not indicate an accumulating receiver allocation
across the five measured cycles.

The production shutdown implementation was subsequently updated
to detach the IRQ handler after successful Bluetooth deactivation.

### IRQ Cleanup Regression Tests

Six additional desktop tests validated:

- IRQ detachment during successful shutdown.
- Idempotent repeated shutdown.
- IRQ handler registration after restart.
- Retry behavior after simulated IRQ detachment failure.
- Preservation of the original startup failure.
- Preservation of another active Bluetooth owner.
- Continued access to buffered packets after IRQ detachment.

These behaviors are covered by six test cases, with some
test cases checking more than one behavior.

The first complete regression run after the production change
reported 106 successful tests and one test error.

The failing test attempted to deliver a simulated advertisement
through an IRQ handler that had already been detached.

The test was corrected to retain the previous callback reference
and invoke it directly after shutdown.

This verified that a simulated late callback is ignored while
the registered handler remains detached.

The correction changed the test implementation only.

The complete desktop regression suite subsequently passed
107 of 107 tests.

The simulated late callback test does not establish whether
the physical firmware can deliver a callback after detachment.

The receiver assumes exclusive Bluetooth ownership during its
active lifecycle and any required cleanup retry.

### Physical Resource Regression After IRQ Correction

Two warm-up cycles were followed by ten measured cycles using
fresh receiver instances.

Each measured cycle included approximately five seconds of
live reception, shutdown, receiver deletion and garbage
collection.

No external IRQ detachment was required.

| Parameter | Recorded value |
|---|---:|
| Measured cycles passed | 10/10 |
| BLE advertisements | 1428 |
| Target packets | 37 |
| Successfully decoded packets | 37 |
| New measurements | 24 |
| Duplicate measurements | 13 |
| Unexpected queue overflows | 0 |
| Queue high-water mark | 1 |
| First released heap checkpoint | 406048 B |
| Released heap checkpoints, cycles 2-10 | 405952 B |
| Observed recovery after deletion per cycle | 1696 B |
| First-to-last released heap difference | 96 B |
| Final heap checkpoint | 406080 B |

All measured cycles completed successfully.

The released heap checkpoints remained unchanged from the
second through the tenth measured cycle.

The observed heap recovery is not an exact measurement of
receiver object size. Different checkpoints include different
temporary runtime allocations.

The results support successful receiver resource release under
the measured conditions, but do not prove unrestricted
memory leak absence.

### Final Physical Receiver Regression

The corrected production receiver was tested using one
300-second continuous reception session followed by three
10-second restart sessions.

All four sessions used the same receiver instance.

| Session | BLE advertisements | Target packets | Decoded packets | New measurements | Duplicates |
|---|---:|---:|---:|---:|---:|
| Continuous 300-second session | 9139 | 209 | 209 | 115 | 94 |
| Restart 1 | 282 | 8 | 8 | 4 | 4 |
| Restart 2 | 376 | 7 | 7 | 5 | 2 |
| Restart 3 | 366 | 7 | 7 | 4 | 3 |
| Total | 10163 | 231 | 231 | 128 | 103 |

All four sessions passed.

No unexpected queue overflows, scan errors, decoding errors,
malformed packets, address mismatches or unavailable sequences
were reported.

The queue high-water mark was one packet in every session.
All final queue depths were zero.

Every completed reporting window contained new measurements.

| Continuous session heap checkpoint | Free heap (B) |
|---|---:|
| Before startup | 404672 |
| After activation | 404560 |
| Minimum sampled after garbage collection | 404144 |
| After shutdown | 404480 |
| Observed net reduction | 192 |

Each of the three restart sessions produced the same
garbage-collected heap checkpoints:

| Restart heap checkpoint | Free heap (B) |
|---|---:|
| Before startup | 404576 |
| After activation | 404464 |
| Minimum sampled | 404208 |
| After shutdown | 404384 |

Deleting the final receiver instance increased the observed
free heap from 404816 to 406352 bytes.

The final receiver regression passed without external IRQ
handler detachment.

The 30-minute endurance test was not repeated after the final
IRQ correction. The post-correction physical validation
consisted of the resource regression and final reception
and restart regression described above.

### Receiver Statistics Interpretation

Receiver statistics distinguish received advertisements,
structurally valid RAWv2 packets, target packets, decoded
packets and accepted new measurements.

A received advertisement is not necessarily a new measurement.

After reception has stopped and statistics are no longer
changing, the following accounting relationships can be checked:

~~~text
advertisements_received =
    rawv2_received + malformed_packets + ignored_packets

rawv2_received =
    target_received + other_ruuvi_received + address_mismatches

target_received =
    decoded_packets + decode_errors + queue_overflows + queue_depth

decoded_packets =
    new_measurements + duplicate_measurements + unavailable_sequences
~~~

These relationships describe packets observed by the receiver.
They cannot account for radio packets that were never delivered
to the Bluetooth callback.

Live statistics snapshots may contain values sampled while
reception is still updating the counters.

A poll operation returning None does not necessarily mean that
the queue is empty. Duplicate measurements, unavailable sequence
numbers and decoding failures can also produce this result.

Queue depth should be used when verifying that all pending
packets have been drained.

### Runtime Cleanup and Privacy Verification

The physical production receiver diagnostics used temporary
host-side scripts with the application source directory mounted
through mpremote.

The temporary scripts were removed after execution.

On the initially empty development Pico, the following
command verifies filesystem and Bluetooth cleanup:

~~~powershell
python -m mpremote connect COM3 exec "import os, gc, bluetooth; gc.collect(); print('Filesystem:', os.listdir()); print('Bluetooth active:', bluetooth.BLE().active()); print('Free heap:', gc.mem_free()); assert not os.listdir(); assert not bluetooth.BLE().active()"
~~~

The final separate cleanup verification reported:

~~~text
Filesystem: []
Bluetooth active: False
Free heap: 426880
~~~

The free heap value is a recorded observation, not a universal
acceptance threshold.

This filesystem assertion is intended only for the initially
empty development Pico. It must not be used as an acceptance
criterion for a device containing an installed application.

The private local sensor configuration must remain excluded
from Git.

~~~powershell
git check-ignore -v -- src/config_local.py
git ls-files -- src/config_local.py
~~~

The first command must identify the applicable ignore rule.
The second command must produce no tracked file entry.

The actual dedicated sensor MAC address must not be included
in public logs, screenshots, raw payload examples or committed
configuration files.

### Production Receiver Diagnostic Conclusion

| Validation area | Result |
|---|---|
| Desktop unit tests | PASS - 107/107 |
| MicroPython compatibility after correction | PASS |
| Physical target reception | PASS |
| Bounded FIFO queue behavior | PASS |
| Deliberate saturation and recovery | PASS |
| Receiver restart behavior | PASS |
| Thirty-minute endurance before lifecycle corrections | PASS |
| Simulated lifecycle failure handling | PASS |
| IRQ resource investigation and correction | PASS |
| Physical resource regression after correction | PASS - 10/10 |
| Final physical reception and restart regression | PASS - 4/4 |
| Runtime cleanup | PASS |
| Private configuration protection | PASS |
| Complete production application integration | Pending |
| Outdoor reception and deployment endurance | Pending |

The production BLE receiver has passed its dedicated functional
and physical validation phase.

The remaining application work includes DHT22 integration,
measurement validation, sensor state and freshness management,
display rendering, button handling, display power saving,
automatic startup and complete standalone application testing.

## Production DHT22 Acquisition Diagnostics

The production acquisition module is implemented in
[`src/dht22_sensor.py`](../src/dht22_sensor.py).

The earlier standalone diagnostic scripts remain
available for basic hardware troubleshooting.

The production module validation additionally covers
scheduling, exception handling, diagnostic statistics,
resource behavior and coexistence with BLE reception.

### Desktop Regression

From the repository root:

```shell
python -m unittest discover -s tests -v
```

The complete suite contains 227 tests, including
60 dedicated DHT22 acquisition tests and
51 dedicated measurement validation tests.

The desktop tests use simulated sensors and clocks.
They do not require a connected Pico.

### Physical Connection Troubleshooting

| Symptom | Diagnostic action |
| --- | --- |
| All measurements fail | Check power, ground and GP2 data connections |
| Intermittent communication errors | Inspect connector retention and wiring |
| Repeated checksum errors | Inspect wiring and supply stability |
| No immediate startup measurement | Allow the two-second stabilization delay |
| Poll returns None | Inspect attempt and communication error counters |
| Unexpected exception | Investigate the original exception |

Disconnect power before modifying the physical wiring.

The Grove DHT22 sensor is supplied from 3.3 V and uses
GP2 for its data connection.

### Recorded Wiring Failure and Recovery

The initial production physical validation completed
40 unsuccessful measurement attempts.

The acquisition module remained operational and counted
the communication failures.

Disconnected sensor wires were subsequently identified
and reconnected.

The unchanged physical test then completed all
40 measurements successfully.

| Metric | Initial run | Retest |
| --- | ---: | ---: |
| Attempts | 40 | 40 |
| Successful measurements | 0 | 40 |
| Communication failures | 40 | 0 |
| Production code changes | 0 | 0 |

The failed run is retained because it demonstrates
recoverable communication error behavior as well as
the importance of reliable physical connections.

### Native Checksum Error Investigation

The native MicroPython DHT driver was investigated
after the initial production exception handling review.

The driver exposed a native buffer-reading function.
Its source file could not be opened from the runtime
filesystem.

A temporary injected buffer reader supplied valid
and invalid checksum data to the native DHT class.

The invalid checksum raised:

```text
Exception: checksum error
```

The exception was an exact plain `Exception`, not an
`OSError`, and its argument tuple contained the single
string `checksum error`.

The production module was updated to recognize this
specific recoverable failure without suppressing
unrelated exceptions.

The original native buffer reader was restored after
testing.

No physical measurements were performed by the
checksum injection probe.

### Scheduler Boundary Diagnostics

The target tick period was measured as 1073741824 ms.

The initial unrestricted maximum measurement interval
could exceed the valid positive tick difference range.

The production interval range is now restricted to
2000 through 3600000 ms.

Startup, normal recurring and maximum interval
wraparound tests passed.

The scheduler must still be polled regularly and is
not designed to reconstruct arbitrarily long periods
without polling.

### Combined Sensor Diagnostics

The production DHT22 and BLE modules completed six
physical test phases, including a continuous
30-minute endurance phase.

| Diagnostic metric | Result |
| --- | ---: |
| Successful DHT22 measurements | 257/257 |
| BLE advertisements | 87712 |
| New RuuviTag measurements | 809 |
| DHT22 communication errors | 0 |
| BLE decoding errors | 0 |
| BLE queue overflows | 0 |
| Queue high watermark | 2/16 |

Successful DHT22 acquisition occupied approximately
271 to 274 ms.

No increase in BLE queue capacity was required.

### Resource and Cleanup Diagnostics

The combined endurance phase started with 395648 bytes
of free heap and ended before receiver shutdown with
395040 bytes.

The sampled difference was 608 bytes.

The six phase-return heap observations differed by
only 16 bytes between the first and final phases.

Independent cleanup confirmed:

- Bluetooth inactive.
- Empty Pico filesystem.
- Free heap of 426880 bytes.
- Temporary host test file removed.
- Production source files unchanged during testing.

These observations support resource stability under
the tested conditions but do not prove unlimited
memory stability.

### Ubuntu USB Enumeration Investigation

The intermediate development revision was successfully
cloned and tested on Ubuntu 24.04 LTS.

The Python environment, mpremote installation, local
configuration and serial group membership were prepared.

The Pico did not enumerate through the tested Ubuntu
USB connections, including an attempted BOOTSEL
connection.

No corresponding USB device was observed.

A charge-only USB cable was suspected, but the cause
was not conclusively established.

No firmware replacement or USB driver modification was
required to continue testing on Windows.

The known working Windows connection was retained
for physical validation.

### Production Diagnostic Scope

The temporary production validation scripts were
executed from the host and removed after testing.

They are not additional permanent diagnostic files
in this repository.

The permanent unit tests and existing hardware
diagnostic scripts remain available for reproduction
of their respective test scopes.

The full combined production test results are recorded
in [the validation documentation](../docs/testing.md).

Display integration, application freshness behavior,
calibrated sensor accuracy and final power consumption
remain pending.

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

## Production Measurement Validation Diagnostics

The production validation module is `src/validation.py`.
Its functions accept measurements from the DHT22
acquisition module and the production BLE receiver.

Validation is separate from physical acquisition,
protocol decoding and future sensor state management.

### Desktop Validation Tests

Run the dedicated validation tests from the repository root:

~~~bash
python -m unittest discover -s tests -p test_validation.py -v
~~~

Expected result: 51 tests passed.

Run the complete desktop regression:

~~~bash
python -m unittest discover -s tests -q
~~~

Expected result: 227 tests passed.

Neither command requires a connected Pico.

### Validation Rejection Diagnostics

| Reason | Diagnostic action |
| --- | --- |
| invalid_measurement | Verify that a measurement dictionary was supplied |
| invalid_data_format | Verify RAWv2 decoding and format 5 |
| invalid_temperature | Check availability, numeric type and configured temperature range |
| invalid_humidity | Check availability, numeric type and humidity range |
| invalid_pressure | Check decoded pressure availability and units in hPa |
| invalid_sequence | Check RAWv2 sequence availability and integer range |
| invalid_rssi | Check receiver metadata and configured RSSI range |
| invalid_timestamp | Check that received_ms is a non-negative integer |

Inspect the configured acceptance limits in `src/config.py`.

Do not relax measurement limits merely to hide a sensor,
decoder or acquisition fault.

A returned measurement with a validation error must be
distinguished from an acquisition poll returning None.

A DHT22 poll returning None may indicate that no
measurement is due or that an acquisition error occurred.
Inspect the acquisition statistics to distinguish these
conditions.

A BLE receiver poll returning None may indicate an empty
queue, a duplicate measurement or another receiver-level
rejection. Inspect the receiver statistics separately.

### Synthetic Validation Example

The following example uses synthetic data only:

~~~python
from src.validation import validate_dht22

measurement = {
    "temperature": 23.5,
    "humidity": 42.0,
    "received_ms": 2000,
}

print(validate_dht22(measurement))

measurement["temperature"] = 999

print(validate_dht22(measurement))
~~~

Expected output:

~~~text
(True, None)
(False, 'invalid_temperature')
~~~

For direct MicroPython imports with the source directory
mounted, use `from validation import validate_dht22`.

### Recorded Native and Physical Results

| Diagnostic | Recorded result |
| --- | --- |
| Native MicroPython assertions | 243/243 PASS |
| Repeated validation calls | 40000 PASS |
| Repeated validation heap reduction | 80 bytes |
| Physical test duration | 120 seconds |
| Accepted DHT22 measurements | 12 |
| Accepted RuuviTag measurements | 48 |
| Rejected physical measurements | 0 |
| Physical sampled free heap | 395872 bytes |
| Independent cleanup heap | 426880 bytes |

These results are historical reference measurements,
not universal heap requirements for future firmware
or application revisions.

### Privacy and Integration Boundaries

Do not publish the configured sensor MAC address,
private configuration contents or live raw payloads
containing the private sensor identity.

Validation does not maintain last-valid measurement state
or calculate freshness.

A future state management layer must preserve the most
recent accepted measurement when a new measurement
is rejected.

See [Testing](../docs/testing.md) and
[Architecture](../docs/architecture.md) for the recorded
validation results and integration contract.
