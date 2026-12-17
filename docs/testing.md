# Hardware and Software Validation and Testing

## Overview

Initial hardware validation was performed on 2026-12-14.

The purpose of these tests was to verify that the Raspberry
Pi Pico 2 WH can operate the Pimoroni display, DHT22 sensor
and Bluetooth LE receiver simultaneously.

Testing was performed incrementally before developing
the persistent weather display application.

Subsequent software validation established independent
RAWv2 decoder compatibility with both desktop Python
and MicroPython on the Pico 2 WH.

On 2026-12-15, the dedicated RuuviTag was activated
and preliminary live BLE reception, RAWv2 decoding,
sensor identity filtering and duplicate detection
were successfully validated.

On 2026-12-15 and 2026-12-16, the production Bluetooth
LE receiver underwent automated desktop validation,
physical MicroPython testing, endurance testing and
resource management regression testing.

The final receiver implementation passed 107 automated
tests and the final physical functional regression.

Complete production application integration remains
a separate development and validation stage.

## Test Environment

| Component | Configuration |
|---|---|
| Microcontroller | Raspberry Pi Pico 2 WH |
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Display | Pimoroni Pico Display Pack 2.0 |
| Display resolution | 320 x 240 |
| Framebuffer | RGB565 |
| Backlight | 50 percent |
| Indoor sensor | Grove DHT22 / AM2302 |
| DHT22 GPIO | GP2 |
| DHT22 supply voltage | 3.3 V |
| Development computer | Windows 11 |
| Programming utility | mpremote 1.29.0 |
| USB serial port | COM3 |
| Power source | Development computer USB |

All initial hardware tests were executed using temporary MicroPython code.

No persistent application was installed on the Pico.

## Test Summary

| ID | Test | Result |
|---|---|---|
| T01 | Firmware and USB communication | PASS |
| T02 | Required module imports | PASS |
| T03 | Bluetooth LE initialization | PASS |
| T04 | Passive Bluetooth LE scanning | PASS |
| T05 | Ruuvi RAWv2 packet detection | PASS |
| T06 | Display software initialization | PASS |
| T07 | Physical display operation | PASS |
| T08 | Standalone DHT22 measurements | PASS |
| T09 | DHT22 and display integration | PASS |
| T10 | Full system integration | PARTIAL PASS |
| T11 | Recovery from DHT22 power loss | PASS |
| T12 | Repeat 60-cycle integration test | PASS |
| T13 | Dedicated RuuviTag activation | PASS |
| T14 | Ruuvi RAWv2 measurement decoding | PASS - independent decoder and production receiver |
| T15 | MAC address filtering | PASS - production receiver |
| T29 | Desktop Python automated validation | PASS |
| T30 | MicroPython compatibility | PASS |
| T31 | Production BLE live reception | PASS |
| T32 | Queue saturation and recovery | PASS |
| T33 | Repeated receiver lifecycle | PASS |
| T34 | 30-minute endurance test | PASS |
| T35 | Lifecycle failure handling | PASS |
| T36 | IRQ reference retention diagnostics | PASS |
| T37 | IRQ cleanup and resource regression | PASS |
| T38 | Final production receiver regression | PASS |

The production receiver results are documented in
[Production BLE Receiver Validation](#production-ble-receiver-validation).

T34 was performed before the final lifecycle and IRQ
cleanup refinements. T37 and T38 validate the refined
implementation under their respective test conditions.

The initial full system integration test (T10) did not meet
the original 60/60 successful DHT22 measurement criterion
because of an accidental sensor power disconnection.

The subsequent integration retest (T12) achieved 60 successful
DHT22 measurements without errors while receiving 5585 BLE
advertisements, including 216 matching Ruuvi RAWv2 advertisements.

The original T10 result is retained as part of the development
history. The successful T12 retest satisfies the original
60-cycle functional acceptance criterion.

See [Diagnostic Script Validation](#diagnostic-script-validation)
for the complete retest results.

## T01 - Firmware and USB Communication

### Objective

Verify that the installed firmware is operational and
accessible through the USB serial interface.

### Results

| Parameter | Result |
|---|---|
| Platform | rp2 |
| Board | pico2_w |
| Microcontroller | RP2350 |
| USB serial connection | COM3 |
| Free MicroPython heap | 426,880 bytes |
| Allocated MicroPython heap | 4,864 bytes |
| Initial filesystem | Empty |

Result: PASS.

## T02 - Required Module Imports

### Objective

Verify that the firmware provides the modules required
for the planned weather display application.

| Module | Result |
|---|---|
| bluetooth | PASS |
| picographics | PASS |
| dht | PASS |

The machine, gc and time modules were also successfully
used during subsequent hardware tests.

Result: PASS.

## T03 - Bluetooth LE Initialization

### Objective

Verify that the Bluetooth LE interface can be initialized,
activated and deactivated.

| Parameter | Result |
|---|---|
| Free heap before activation | 426,960 bytes |
| Free heap after activation | 426,832 bytes |
| Observed heap difference | 128 bytes |
| Bluetooth activation | Successful |
| Bluetooth deactivation | Successful |

The observed heap difference does not include all native
Bluetooth stack memory allocations.

Result: PASS.

## T04 - Passive Bluetooth LE Scanning

### Objective

Verify that the Pico can receive nearby Bluetooth LE
advertisements.

### Configuration

| Parameter | Value |
|---|---|
| Scan duration | 10 seconds |
| Scan interval | 30,000 microseconds |
| Scan window | 30,000 microseconds |
| Scan mode | Passive |

### Results

| Parameter | Result |
|---|---|
| BLE advertisements received | 289 |
| Free heap after test | 426,704 bytes |
| Bluetooth shutdown | Successful |

Result: PASS.

## T05 - Ruuvi RAWv2 Packet Detection

### Objective

Verify that Ruuvi RAWv2 advertisements can be identified
among nearby Bluetooth LE advertisements.

The test inspected manufacturer-specific advertisement
data using the following identifiers:

| Parameter | Value |
|---|---|
| Advertisement data type | 0xFF |
| Ruuvi manufacturer ID | 0x0499 |
| Data format | 5 |
| Expected RAWv2 payload length | 24 bytes |
| Scan duration | 30 seconds |

### Results

| Parameter | Result |
|---|---|
| Total BLE advertisements | 1,004 |
| Detected Ruuvi RAWv2 advertisements | 19 |
| Detected payload length | 24 bytes |
| Detected data format | 5 |
| Latest received RSSI | -71 dBm |
| Free heap after test | 425,952 bytes |

Result: PASS.

### Limitations

This test verified packet detection only.

Measurement decoding, sensor identity verification and
MAC address filtering were not tested.

The dedicated RuuviTag intended for this project had not
yet been activated.

The detected advertisements originated from an already
active nearby Ruuvi-compatible device whose identity
was not independently verified.

No changes were made to the existing weather dashboard
or its RuuviTag installation.

## T06 - Display Software Initialization

### Objective

Verify that PicoGraphics can initialize the display
configuration and allocate the RGB565 framebuffer.

The physical display was not connected during this test.

| Parameter | Result |
|---|---|
| Configured width | 320 pixels |
| Configured height | 240 pixels |
| Free heap before initialization | 426,624 bytes |
| Free heap after initialization | 272,784 bytes |
| Observed heap reduction | 153,840 bytes |
| Theoretical RGB565 framebuffer | 153,600 bytes |

The remaining heap was approximately 266.4 KiB.

Result: PASS.

This test did not verify physical display output.

## T07 - Physical Display Operation

### Objective

Verify physical display operation after the GPIO header
modifications.

The display was connected to the Pico and the display
initialization test was repeated.

### Results

| Parameter | Result |
|---|---|
| Physical display output | Confirmed |
| Display resolution | 320 x 240 |
| Backlight setting | 50 percent |
| Free heap before initialization | 426,624 bytes |
| Free heap after initialization | 272,784 bytes |

The display successfully rendered the diagnostic text:

    Pico Weather Display
    DISPLAY OK

Result: PASS.

## T08 - Standalone DHT22 Measurements

### Objective

Verify DHT22 operation through GP2 using the modified
GPIO headers and the regulated 3.3 V power supply.

### Configuration

| Parameter | Value |
|---|---|
| Measurement count | 10 |
| Measurement interval | 5 seconds |
| Initial stabilization delay | 3 seconds |

### Recorded Measurements

| Sample | Temperature (C) | Humidity (% RH) |
|---:|---:|---:|
| 1 | 24.2 | 25.7 |
| 2 | 24.3 | 25.4 |
| 3 | 24.3 | 25.1 |
| 4 | 24.3 | 24.9 |
| 5 | 24.3 | 24.6 |
| 6 | 24.3 | 24.5 |
| 7 | 24.4 | 24.3 |
| 8 | 24.3 | 24.2 |
| 9 | 24.3 | 24.1 |
| 10 | 24.4 | 23.9 |

### Results

| Parameter | Result |
|---|---|
| Successful measurements | 10 |
| Failed measurements | 0 |
| Success rate | 100 percent |
| Temperature range | 24.2 to 24.4 C |
| Humidity range | 23.9 to 25.7 percent RH |
| Final free heap | 425,792 bytes |

Result: PASS.

Measurement accuracy was not independently verified
against a calibrated reference instrument.

## T09 - DHT22 and Display Integration

### Objective

Verify simultaneous DHT22 measurements and display
rendering.

The diagnostic display included temperature, humidity,
sensor status and test progress.

### Recorded Measurement Ranges

| Parameter | Observed range |
|---|---|
| Temperature | 24.2 to 24.3 C |
| Relative humidity | 23.6 to 24.6 percent RH |

Individual sample values have not been independently
verified against the original test output.

### Results

| Parameter | Result |
|---|---|
| Successful measurements | 10 |
| Failed measurements | 0 |
| Success rate | 100 percent |
| Initial free heap | 271,088 bytes |
| Final free heap | 270,976 bytes |
| Observed heap reduction | 112 bytes |

Result: PASS.

The diagnostic program completed successfully. Physical
display output was confirmed separately in T07, but was
not independently documented for this test.

## T10 - Full System Integration

### Objective

Verify simultaneous operation of the following components:

- DHT22 temperature and humidity measurements.
- PicoGraphics display rendering.
- Continuous passive Bluetooth LE scanning.
- Bluetooth advertisement counting.
- MicroPython heap monitoring.
- Sensor error handling.
- Diagnostic status display.

### Configuration

| Parameter | Value |
|---|---|
| Measurement count | 60 |
| Measurement interval | 5 seconds |
| Approximate test duration | 5 minutes |
| Bluetooth scan mode | Continuous passive scanning |
| Bluetooth scan interval | 30,000 microseconds |
| Bluetooth scan window | 30,000 microseconds |
| Garbage collection | Every measurement cycle |

### Recorded Checkpoints

| Sample | DHT22 OK | Errors | BLE packets | Free heap (bytes) |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 85 | 269,616 |
| 10 | 10 | 0 | 1,365 | 269,616 |
| 20 | 20 | 0 | 3,030 | 269,616 |
| 30 | 27 | 3 | 4,845 | 269,552 |
| 40 | 37 | 3 | 7,503 | 269,552 |
| 50 | 47 | 3 | 10,125 | 269,552 |
| 60 | 57 | 3 | 12,744 | 269,552 |

### Final Results

| Parameter | Result |
|---|---|
| Total measurement attempts | 60 |
| Successful measurements | 57 |
| Failed measurements | 3 |
| Overall success rate | 95 percent |
| BLE advertisements received | 12,744 |
| Initial free heap | 269,744 bytes |
| Minimum free heap | 269,552 bytes |
| Final free heap | 269,680 bytes |
| Maximum observed heap reduction | 192 bytes |
| Final heap reduction | 64 bytes |
| Bluetooth shutdown | Successful |
| Software crash | None observed |

Approximately 263 KiB of MicroPython heap remained
available during simultaneous component operation.

### Observed Error

The following error occurred three times:

    [Errno 110] ETIMEDOUT

The operator accidentally disconnected the red DHT22
power wire while adjusting the hardware.

The wire was subsequently reconnected.

Normal sensor measurements resumed without restarting
the diagnostic program or the Pico.

No additional DHT22 errors were reported after recovery.

### Assessment

The Pico successfully operated the display, DHT22 and
Bluetooth LE receiver simultaneously.

The original 60/60 successful measurement criterion
was not met.

The observed failures were attributed to the reported
physical sensor power disconnection.

Result: PARTIAL PASS.

A repeat integration test with mechanically secured
connections remains necessary.

## T11 - Recovery from DHT22 Power Loss

### Objective

Evaluate system behavior during temporary loss of the
DHT22 sensor.

This test was not originally planned. It resulted from
the accidental power disconnection during T10.

### Observations

| Parameter | Result |
|---|---|
| Sensor power interrupted | Yes |
| Measurement errors detected | Yes |
| Error counter updated | Yes |
| Diagnostic program continued | Yes |
| BLE scanning continued | Yes |
| Sensor power restored | Yes |
| Automatic measurement recovery | Yes |
| Manual software restart required | No |
| Pico reboot required | No |

Result: PASS.

This demonstrates basic recovery from a temporary
DHT22 power interruption under the tested conditions.

It does not establish recovery from every possible
sensor or communication failure.

## Memory Usage Analysis

| Configuration | Free heap (bytes) |
|---|---:|
| Initial firmware verification | 426,880 |
| Display initialized | 272,784 |
| DHT22 standalone, final | 425,792 |
| DHT22 and display, final | 270,976 |
| Full integration, initial | 269,744 |
| Full integration, minimum | 269,552 |
| Full integration, final | 269,680 |

The full integration test showed a maximum observed
heap reduction of 192 bytes relative to its initial
measurement.

No progressive heap reduction was observed between
checkpoints 30 and 60.

The results indicate adequate heap capacity for
continued application development.

The short test duration does not establish the absence
of long-term memory leaks.

All memory figures refer to the MicroPython heap,
not total unused physical SRAM.

## Known Issues

### DHT22 Power Connector

The modified 3.3 V branch requires improved mechanical
connector retention and electrical insulation.

This issue must be addressed before final assembly.

### Dedicated RuuviTag

The dedicated outdoor sensor was activated on 2026-12-15
and named Pico Outdoor in Ruuvi Station.

Preliminary live RAWv2 decoding and sensor-specific
filtering have passed validation.

Production BLE reception, local sensor configuration,
packet ownership management and consecutive duplicate
handling have passed component-level validation.

Application-level signal loss recovery, freshness
monitoring and outdoor reception testing remain pending.

The sensor remained indoors near the Pico during
production receiver validation.

### Measurement Accuracy

Sensor readings have not been compared against
calibrated reference instruments.

### Power Consumption

Actual current consumption has not yet been measured.

The planned Apple 5 W USB adapter has not yet been
validated with the complete application.

## Planned Validation

| ID | Planned test | Status |
|---|---|---|
| T12 | Repeat 60-cycle integration test | PASS - 60/60 successful |
| T13 | Dedicated RuuviTag activation | PASS |
| T14 | Ruuvi RAWv2 measurement decoding | PASS - independent decoder and production receiver |
| T15 | MAC address filtering | PASS - production receiver |
| T16 | Sensor freshness monitoring | Pending |
| T17 | RuuviTag signal loss and recovery | Pending |
| T18 | Automatic application startup | Pending |
| T19 | Complete device power-cycle recovery | Pending |
| T20 | Standalone USB power supply validation | Pending |
| T21 | Display button and RGB LED operation | Pending |
| T22 | Current consumption measurement | Pending |
| T23 | 24-hour continuous operation | Pending |
| T24 | Seven-day continuous operation | Pending |
| T25 | Final mechanical assembly validation | Pending |
| T26 | Display inactivity timeout | Pending |
| T27 | Display wake-up using all four buttons | Pending |
| T28 | Sensor acquisition during display blanking | Pending |

Test durations and acceptance criteria will be refined
during application development.

## Reproducible Diagnostic Scripts

Eight reusable diagnostic scripts are available in:

    diagnostics/

| Script | Validation status |
|---|---|
| firmware_check.py | PASS |
| display_test.py | PASS |
| dht22_test.py | PASS |
| ble_scan.py | PASS |
| ruuvi_scan.py | PASS |
| dht22_display_test.py | PASS |
| integration_test.py | PASS |
| ruuvi_decoder_test.py | PASS |

All seven hardware diagnostic scripts and the additional
RAWv2 decoder diagnostic have been executed successfully
on the physical development hardware.

The scripts allow hardware and independent decoder
validation to be repeated without installing the
production application.

Execution instructions, acceptance criteria, recorded
results and troubleshooting guidance are available in
[Hardware Diagnostics](../diagnostics/README.md).

Automated host-side software tests are stored in:

    tests/

Hardware diagnostics and automated software tests
will be maintained separately.

## Conclusion

Initial functional testing confirms that the Raspberry
Pi Pico 2 WH can simultaneously operate the DHT22,
Pimoroni display and Bluetooth LE receiver.

The available MicroPython heap provides sufficient
capacity for continued development of the planned
weather display application.

Basic DHT22 error handling and automatic recovery
were demonstrated during the initial integration test.

The subsequent diagnostic retest completed all 60 DHT22
measurements successfully, with zero measurement errors.

All seven reusable hardware diagnostic scripts and
the independent RAWv2 decoder diagnostic passed
their respective functional validation tests.

Dedicated RuuviTag activation, live RAWv2 decoding
and sensor-specific filtering have subsequently
passed preliminary validation.

The production BLE receiver has subsequently passed
automated and physical component-level validation.

The complete production application, simultaneous
production sensor acquisition and display rendering,
long-term stability, standalone power operation,
display power saving and final mechanical reliability
remain to be validated.

## Related Documentation

- [Hardware](hardware.md)
- [Wiring and GPIO connections](wiring.md)
- [Installation and development environment](installation.md)

---

## Diagnostic Script Validation

Following the initial exploratory hardware tests, seven reusable
diagnostic scripts were created and validated on the physical
development hardware.

These validation runs supplement the earlier test results.
The original observations and results are retained as part of
the project development history.

See [Hardware Diagnostics](../diagnostics/README.md) for execution
instructions, acceptance criteria, and troubleshooting guidance.

### Validation Environment

| Component | Configuration |
| --- | --- |
| Microcontroller | Raspberry Pi Pico 2 WH |
| Processor | RP2350 |
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Firmware build date | 2026-08-31 |
| Display | Pimoroni Pico Display Pack 2.0 |
| Display resolution | 320 x 240 |
| Pixel format | RGB565 |
| Display backlight | 50 percent |
| External sensor | Grove DHT22 / AM2302 |
| DHT22 data GPIO | GP2 |
| Development host | Windows 11 |
| Execution tool | mpremote 1.29.0 |
| Serial port | COM3 |

### Diagnostic Validation Summary

| Diagnostic script | Recorded result | Status |
| --- | --- | --- |
| `firmware_check.py` | All six required modules imported | PASS |
| `display_test.py` | Resolution, five colors and text verified | PASS |
| `dht22_test.py` | 10 successful measurements, zero errors | PASS |
| `ble_scan.py` | 379 BLE advertisements in 10 seconds | PASS |
| `ruuvi_scan.py` | 20 RAWv2 advertisements in 30 seconds | PASS |
| `dht22_display_test.py` | 10 successful measurements, physical display verified | PASS |
| `integration_test.py` | 60 successful measurements, BLE and RAWv2 reception | PASS |

All seven diagnostic scripts completed successfully.

### Firmware and Runtime Verification

The following required modules imported successfully:

- bluetooth
- picographics
- dht
- machine
- gc
- time

| Parameter | Recorded value |
| --- | ---: |
| Successful imports | 6 |
| Failed imports | 0 |
| Free heap | 425728 bytes |
| Allocated heap | 6016 bytes |
| Root filesystem entries | 0 |

Result: PASS.

### Display Verification

The display successfully rendered red, green, blue, white and
black test screens, followed by the final text-based test screen.

Physical rendering was confirmed by the operator.

| Parameter | Recorded value |
| --- | ---: |
| Display width | 320 pixels |
| Display height | 240 pixels |
| Backlight | 50 percent |
| Initial free heap | 425792 bytes |
| Final free heap | 271920 bytes |
| Observed heap reduction | 153872 bytes |
| Theoretical framebuffer size | 153600 bytes |

Result: PASS.

### Standalone DHT22 Verification

Ten measurements were performed using a five-second interval.

| Measurement | Temperature (C) | Relative humidity (%) |
| ---: | ---: | ---: |
| 1 | 23.1 | 23.8 |
| 2 | 23.6 | 22.4 |
| 3 | 23.6 | 22.4 |
| 4 | 23.6 | 22.5 |
| 5 | 23.6 | 22.6 |
| 6 | 23.6 | 22.6 |
| 7 | 23.7 | 22.6 |
| 8 | 23.6 | 22.5 |
| 9 | 23.7 | 22.4 |
| 10 | 23.6 | 22.4 |

| Parameter | Recorded value |
| --- | ---: |
| Successful measurements | 10 |
| Failed measurements | 0 |
| Success rate | 100 percent |
| Initial free heap | 424144 bytes |
| Minimum free heap | 424000 bytes |
| Final free heap | 424000 bytes |
| Observed heap reduction | 144 bytes |

Result: PASS.

### Bluetooth LE Verification

| Parameter | Recorded value |
| --- | ---: |
| Passive scan duration | 10 seconds |
| Scan interval | 30000 microseconds |
| Scan window | 30000 microseconds |
| BLE advertisements received | 379 |
| Minimum RSSI | -98 dBm |
| Maximum RSSI | -51 dBm |
| Initial free heap | 424976 bytes |
| Free heap with BLE active | 424864 bytes |
| Final free heap | 424912 bytes |
| Observed heap reduction | 64 bytes |
| Bluetooth active after cleanup | No |

Bluetooth activation and scan completion were successful.

Result: PASS.

### Ruuvi RAWv2 Advertisement Verification

| Parameter | Recorded value |
| --- | ---: |
| Passive scan duration | 30 seconds |
| Manufacturer identifier | 0x0499 |
| Data format | 5 |
| Payload length | 24 bytes |
| Total BLE advertisements | 1141 |
| Matching RAWv2 advertisements | 20 |
| Latest Ruuvi RSSI | -88 dBm |
| Minimum Ruuvi RSSI | -88 dBm |
| Maximum Ruuvi RSSI | -75 dBm |
| Initial free heap | 424288 bytes |
| Final free heap | 424160 bytes |
| Observed heap reduction | 128 bytes |
| Bluetooth active after cleanup | No |

The diagnostic confirmed reception and structural recognition
of Ruuvi RAWv2 advertisements.

The originating sensor identity was not independently verified.
The dedicated RuuviTag intended for this project had not yet
been activated.

Result: PASS.

### DHT22 and Display Integration Verification

Ten measurements were performed while updating the physical
display after every measurement.

| Measurement | Temperature (C) | Relative humidity (%) |
| ---: | ---: | ---: |
| 1 | 23.7 | 22.3 |
| 2 | 23.7 | 22.5 |
| 3 | 23.7 | 22.4 |
| 4 | 23.7 | 22.4 |
| 5 | 23.7 | 22.3 |
| 6 | 23.7 | 22.3 |
| 7 | 23.7 | 22.4 |
| 8 | 23.7 | 22.4 |
| 9 | 23.7 | 22.3 |
| 10 | 23.7 | 22.4 |

| Parameter | Recorded value |
| --- | ---: |
| Successful measurements | 10 |
| Failed measurements | 0 |
| Success rate | 100 percent |
| Initial free heap | 268928 bytes |
| Minimum free heap | 268768 bytes |
| Final free heap | 268768 bytes |
| Observed heap reduction | 160 bytes |

Physical inspection confirmed correct rendering of temperature,
humidity, sensor status, measurement counters and free heap.

All displayed text fitted within the available screen area.

<img src="images/dht22-display-test.jpg" width="600" alt="Completed DHT22 and display integration test">

*Completed diagnostic test showing 10 successful measurements,
zero errors, and 262 KiB of free heap.*

Result: PASS.

### Full System Integration Retest

The full system integration diagnostic extended the earlier
exploratory integration test with RAWv2 advertisement recognition
and separate Ruuvi packet counters.

The test combined:

- DHT22 temperature and humidity measurements.
- Physical display rendering.
- Continuous passive BLE scanning.
- Ruuvi RAWv2 advertisement recognition.
- Measurement error handling.
- Heap monitoring.
- Bluetooth cleanup.

Sixty measurement cycles were performed with a target interval
of five seconds.

#### Recorded Measurement Checkpoints

| Cycle | DHT22 successful | Errors | BLE packets | RAWv2 packets | Free heap (B) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 0 | 69 | 1 | 267632 |
| 10 | 10 | 0 | 982 | 34 | 267632 |
| 20 | 20 | 0 | 2113 | 70 | 267632 |
| 30 | 30 | 0 | 3265 | 106 | 267632 |
| 40 | 40 | 0 | 3802 | 143 | 267632 |
| 50 | 50 | 0 | 4813 | 176 | 267632 |
| 60 | 60 | 0 | 5520 | 212 | 267632 |

#### Final Results

| Parameter | Recorded value |
| --- | ---: |
| Measurement phase duration | 300.0 seconds |
| Successful DHT22 measurements | 60 |
| Failed DHT22 measurements | 0 |
| DHT22 success rate | 100 percent |
| Total BLE advertisements | 5585 |
| Ruuvi RAWv2 advertisements | 216 |
| Latest Ruuvi RSSI | -73 dBm |
| Initial free heap | 267760 bytes |
| Minimum observed free heap | 267632 bytes |
| Final free heap | 267712 bytes |
| Maximum observed heap reduction | 128 bytes |
| Final observed heap reduction | 48 bytes |
| Bluetooth active after cleanup | No |

The final packet counters include advertisements received outside
the reported measurement checkpoints, before Bluetooth cleanup.

The free heap remained at 267632 bytes at every reported
measurement checkpoint.

No DHT22 measurement errors or unhandled exceptions were observed
during this validation run.

<img src="images/system-integration-test.jpg" width="600" alt="Full system integration diagnostic running on the physical Pico weather display">

*Full system integration test in progress at measurement cycle
9 of 60. The photograph confirms simultaneous sensor measurements,
display rendering, BLE reception and RAWv2 packet recognition.*

Result: PASS.

### Comparison with the Initial Integration Test

| Parameter | Initial exploratory test | Diagnostic retest |
| --- | ---: | ---: |
| Measurement cycles | 60 | 60 |
| Successful DHT22 measurements | 57 | 60 |
| Failed DHT22 measurements | 3 | 0 |
| DHT22 success rate | 95 percent | 100 percent |
| BLE advertisements | 12744 | 5585 |
| RAWv2 packet recognition | Not implemented | 216 packets |
| Maximum observed heap reduction | 192 B | 128 B |
| Final observed heap reduction | 64 B | 48 B |

The three DHT22 errors in the initial test coincided with an
accidental disconnection of the sensor power lead.

The sensor recovered after reconnection without restarting the
entire system.

The diagnostic retest achieved the original target of 60
successful measurements without errors.

BLE packet counts depend on the surrounding radio environment
and are not directly comparable as performance benchmarks.

The successful retest does not independently establish permanent
mechanical connector retention.

### Heap Memory Summary

| Diagnostic | Initial free heap (B) | Final free heap (B) | Reduction (B) |
| --- | ---: | ---: | ---: |
| Firmware | Not recorded | 425728 | Not applicable |
| Display | 425792 | 271920 | 153872 |
| DHT22 | 424144 | 424000 | 144 |
| BLE | 424976 | 424912 | 64 |
| Ruuvi RAWv2 | 424288 | 424160 | 128 |
| DHT22 and display | 268928 | 268768 | 160 |
| Full integration | 267760 | 267712 | 48 |

Approximately 261 KiB of MicroPython heap remained available
after the full integration diagnostic.

Initial heap measurements were taken at different initialization
stages depending on the diagnostic script.

These observations do not represent total physical SRAM usage
or complete native driver memory consumption.

Short-duration heap stability does not establish the absence
of long-term memory leaks.

### Validation Conclusion

All seven reusable diagnostic scripts passed their respective
hardware validation tests.

The results establish preliminary functional compatibility
between the Pico 2 WH, Pico Display Pack 2.0, Grove DHT22
sensor and passive BLE reception.

The successful integration retest satisfies the earlier
60-cycle functional test target.

The following areas remain outside the scope of this validation:

- Dedicated RuuviTag activation and identification.
- RAWv2 measurement decoding.
- Configured sensor MAC filtering.
- Sensor freshness and stale-data handling.
- Production application implementation.
- Automatic startup and power-cycle recovery.
- Long-term stability.
- Calibrated measurement accuracy.
- Power consumption measurements.
- Button and RGB status LED validation.
- Permanent mechanical connector retention.

No production application was installed on the Pico during
these diagnostic validation runs.

## RAWv2 Decoder Software Validation

### Objective

Verify that the hardware-independent RAWv2 decoder
preserves the original decoding behavior and operates
correctly under MicroPython on the Raspberry Pi Pico 2 WH.

The decoder and original unit tests were adapted from
the related Raspberry Pi Zero weather dashboard project
with the original project owner's permission.

### Source Files

| File | Purpose |
|---|---|
| [ruuvi_decoder.py](../src/ruuvi_decoder.py) | Hardware-independent RAWv2 decoder |
| [test_ruuvi_decoder.py](../tests/test_ruuvi_decoder.py) | Desktop Python unit tests |
| [ruuvi_decoder_test.py](../diagnostics/ruuvi_decoder_test.py) | MicroPython functional and repeated decoding tests |

The MicroPython adaptation removed the desktop typing
dependency and function type annotations, and changed
the struct.unpack_from offset to a positional argument.

The original decoding formulas, unavailable-value
handling and 12 returned data fields were retained.

### Test Environment

| Component | Configuration |
|---|---|
| Development computer | Windows 11 |
| Desktop Python | 3.13.16 |
| Microcontroller | Raspberry Pi Pico 2 WH |
| Processor | RP2350 |
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Programming utility | mpremote 1.29.0 |
| USB serial port | COM3 |
| Decoder source access | Temporary mpremote mount |
| BLE initialization | Not required |
| Display initialization | Not required |
| DHT22 initialization | Not required |
| Active RuuviTag | Not required |

### Test Data and References

The tests use official RAWv2 protocol test vectors,
an anonymized measurement from the related weather
dashboard project, and deliberately modified payloads.

Protocol specification and official test vectors:

https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2

The official vectors are based on:

https://github.com/ttu/ruuvitag-sensor/tree/master/tests

Original project:

https://github.com/i-xul/raspberry-pi-zero-weather-dashboard

Source provenance and original Git blob identifiers
are recorded in the adapted Python source files.

### Desktop Python Validation

Run the following command from the repository root:

~~~powershell
python -m unittest discover -s tests -p "test_ruuvi_decoder.py" -v
~~~

Both the decoder and unit test files passed Python
syntax validation.

All 15 original unit tests passed.

| Parameter | Recorded result |
|---|---:|
| Python version | 3.13.16 |
| Executed unit tests | 15 |
| Passed unit tests | 15 |
| Failed unit tests | 0 |
| Reported execution time | 0.001 seconds |
| Regression tests after source reference updates | 15/15 passed |

Result: PASS.

### MicroPython Pre-flight Validation

Before executing the decoder diagnostic, the Pico
firmware, USB communication, filesystem and binary
unpacking compatibility were verified.

| Parameter | Recorded result |
|---|---:|
| Free heap | 427040 bytes |
| Allocated heap | 4704 bytes |
| Root filesystem entries | 0 |
| RAWv2 numeric struct size | 17 bytes |
| Positional offset test result | 4860 |

The complete RAWv2 payload consists of a one-byte
data format identifier, 17 bytes of numeric fields
and a six-byte embedded MAC address.

Result: PASS.

### MicroPython Functional Validation

The diagnostic was executed using the following command
from the repository root:

~~~powershell
python -m mpremote connect COM3 mount src run diagnostics/ruuvi_decoder_test.py
~~~

The local src directory was temporarily mounted at
/remote on the Pico.

The diagnostic imported the actual application decoder
rather than maintaining a separate decoder implementation.

All 15 functional test cases were executed on both
desktop Python and MicroPython.

| Test case | Desktop Python | MicroPython |
|---|---|---|
| Protocol constants | PASS | PASS |
| Valid payload | PASS | PASS |
| Maximum encoded values | PASS | PASS |
| Minimum encoded values | PASS | PASS |
| Unavailable measurement values | PASS | PASS |
| Anonymized balcony measurement | PASS | PASS |
| Negative temperature | PASS | PASS |
| Unavailable temperature only | PASS | PASS |
| Unavailable battery voltage only | PASS | PASS |
| Unavailable transmit power only | PASS | PASS |
| Empty payload | PASS | PASS |
| Short payload | PASS | PASS |
| Long payload | PASS | PASS |
| Unsupported data format | PASS | PASS |
| Invalid payload types | PASS | PASS |

MicroPython floating-point comparisons used an absolute
tolerance of 0.00005 in the corresponding field units.

Integer fields and MAC address strings were compared
against their expected values.

Protocol boundary tests verify binary decoding behavior.
They do not establish that all representable values
are physically valid sensor measurements.

Physical measurement validation remains a separate
application responsibility.

Result: PASS.

### Decoder Import Heap Observation

| Parameter | Recorded result |
|---|---:|
| Free heap before decoder import | 415312 bytes |
| Free heap after decoder import | 413552 bytes |
| Observed import heap reduction | 1760 bytes |

Garbage collection was performed before both measurements.

The observed difference was measured in the mount-based
diagnostic environment and may include import-related
runtime allocations.

It is not an isolated measurement of the decoder's
complete memory requirements.

### Repeated Decoding Validation

The diagnostic decoded the same valid RAWv2 payload
1000 times.

Each iteration verified the decoded temperature and
measurement sequence number.

Garbage collection and free heap measurements were
performed at intervals of 100 decodes.

#### Recorded Heap Checkpoints

| Completed decodes | Free heap (B) |
|---:|---:|
| 0 | 412464 |
| 100 | 412464 |
| 200 | 412464 |
| 300 | 412464 |
| 400 | 412464 |
| 500 | 412464 |
| 600 | 412464 |
| 700 | 412464 |
| 800 | 412464 |
| 900 | 412464 |
| 1000 | 412464 |

#### Final Results

| Parameter | Recorded result |
|---|---:|
| Completed decodes | 1000 |
| Failed iterations | 0 |
| Total execution time | 1678 ms |
| Initial free heap | 412464 bytes |
| Minimum sampled free heap | 412464 bytes |
| Final free heap | 412464 bytes |
| Maximum sampled heap reduction | 0 bytes |
| Final heap reduction | 0 bytes |

All recorded heap checkpoints remained unchanged.

The average elapsed test time per iteration was
approximately 1.678 milliseconds.

The execution time includes decoder execution,
test assertions, garbage collection and diagnostic
output. It is not an isolated decoder benchmark.

The heap measurements were sampled after garbage
collection and do not represent transient peak
memory allocation.

No progressive retained heap reduction was observed
during this specific repeated decoding test.

The test does not establish the absence of long-term
memory leaks or memory fragmentation under production
application workloads.

Result: PASS.

### Filesystem Verification

After completing the diagnostic, the Pico root
filesystem was inspected using:

~~~powershell
python -m mpremote connect COM3 exec "import os; print('Filesystem:', os.listdir()); assert not os.listdir(), 'Unexpected persistent files'"
~~~

The recorded filesystem result was an empty list.

No persistent application files were installed during
the decoder diagnostic.

Result: PASS.

### T14 Acceptance Status

The independent RAWv2 decoder has passed functional
validation on both supported Python environments.

Completed validation:

- Desktop Python syntax validation.
- All 15 desktop Python unit tests.
- MicroPython binary unpacking compatibility.
- All 15 MicroPython functional tests.
- All 1000 repeated payload decodes.
- Sampled heap stability during repeated decoding.
- Temporary source mounting and filesystem verification.

Subsequent preliminary live validation:

- Dedicated RuuviTag activation and identification.
- Live RAWv2 payload extraction from BLE advertisements.
- Live measurement decoding using the application decoder.
- Sensor-specific MAC address filtering.
- Duplicate measurement sequence detection.

Subsequent production receiver validation:

- Production BLE receiver implementation.
- Local sensor configuration.
- Bounded packet buffering and ownership management.
- Production consecutive duplicate handling.
- Live target measurement decoding.
- Bluetooth lifecycle and resource cleanup.

Remaining application validation:

- Physical measurement range validation.
- Sensor freshness monitoring.
- Integration with the display and DHT22 measurements.
- Long-term production runtime stability.

T14 result: PASS for independent decoder, preliminary
live decoding and production receiver component-level
measurement decoding.

See [Production BLE Receiver Validation](#production-ble-receiver-validation)
for the subsequent production receiver results.

See [Live RuuviTag Validation](#live-ruuvitag-validation)
for the subsequent live test results.

## Live RuuviTag Validation

Validation date: 2026-12-15.

### Objectives

- Activate and identify the dedicated RuuviTag.
- Confirm reception of live RAWv2 advertisements.
- Verify the BLE address and embedded RAWv2 MAC address.
- Decode live measurements using the application decoder.
- Reject advertisements from other Ruuvi sensors.
- Identify duplicate measurement sequence numbers.
- Observe heap usage and packet buffering behavior.
- Compare decoded measurements with Ruuvi Station.
- Verify Bluetooth cleanup and filesystem integrity.

### Test Environment

| Component | Configuration |
|---|---|
| Microcontroller | Raspberry Pi Pico 2 WH |
| Processor | RP2350 |
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Development host | Windows 11 |
| Programming utility | mpremote 1.29.0 |
| Serial port | COM3 |
| Dedicated sensor name | Pico Outdoor |
| Sensor location during testing | Indoors near the Pico |
| Sensor application | Ruuvi Station |
| BLE scan mode | Passive |
| Test implementation | Temporary development scripts |

The sensor was intentionally placed near the Pico
during validation. Its intended outdoor installation
location was not used for these tests.

The physical sensor MAC address is excluded from
the public documentation and repository.

The existing weather dashboard and its dedicated
RuuviTag installation were not modified.

### Connection Pre-flight

Before the live tests, USB communication, firmware
operation, Bluetooth availability and filesystem
state were verified.

| Parameter | Recorded result |
|---|---:|
| Initial free heap | 427040 bytes |
| Bluetooth module import | PASS |
| Root filesystem entries | 0 |

Result: PASS.

### T13 - Dedicated RuuviTag Activation

The dedicated RuuviTag was activated and identified
in the Ruuvi Station application.

The sensor was named Pico Outdoor to distinguish
it from the existing weather dashboard sensor.

Acceptance criteria:

- Sensor is active and visible in Ruuvi Station.
- Live sensor advertisements are received by the Pico.
- The configured sensor identity matches the received
  BLE address and embedded RAWv2 MAC address.

All criteria were satisfied during the preliminary
activation and targeted reception tests.

Result: PASS.

### Targeted BLE Reception Test

A temporary MicroPython script performed a 30-second
passive BLE scan.

The script inspected advertisement data structures
and checked the following protocol identifiers:

| Parameter | Value |
|---|---|
| Manufacturer-specific advertisement type | 0xFF |
| Ruuvi manufacturer identifier | 0x0499 |
| Data format | 5 |
| Manufacturer-specific AD structure length field | 27 bytes |
| RAWv2 payload length | 24 bytes |
| Scan interval | 30000 microseconds |
| Scan window | 30000 microseconds |
| Scan duration | 30000 milliseconds |

The target sensor was identified using its configured
six-byte MAC address.

The embedded MAC address was checked before accepting
the payload. The BLE address was also required to match
the configured target address.

The scan completion state was captured before explicit
Bluetooth cleanup.

#### Recorded Results

| Parameter | Recorded result |
|---|---:|
| Normal scan completion | Yes |
| Total BLE advertisements | 1229 |
| Ruuvi RAWv2 advertisements | 40 |
| Target RAWv2 advertisements | 23 |
| Other Ruuvi advertisements | 17 |
| Target address mismatches | 0 |
| Manufacturer identifier | 0x0499 |
| Payload length | 24 bytes |
| Data format | 5 |
| BLE address match | Yes |
| Embedded MAC match | Yes |
| Latest target RSSI | -53 dBm |
| Minimum target RSSI | -76 dBm |
| Maximum target RSSI | -53 dBm |
| Initial free heap | 424096 bytes |
| Final free heap | 424048 bytes |
| Observed heap reduction | 48 bytes |
| Bluetooth active after cleanup | No |
| Root filesystem entries | 0 |

All 40 recognized RAWv2 advertisements were accounted
for by the target and other-sensor counters.

The target sensor was successfully distinguished
from other nearby Ruuvi devices.

Result: PASS.

### T14 - Live RAWv2 Measurement Decoding

Two separate 60-second live decoding tests were
performed using temporary development scripts.

The application decoder was used to convert received
RAWv2 payloads into measurement values.

These tests supplement the independent desktop
Python and MicroPython decoder validation.

#### Recorded Packet Results

| Parameter | Test 1 | Test 2 |
|---|---:|---:|
| Duration | 60 seconds | 60 seconds |
| Total BLE advertisements | 2670 | 2604 |
| Ruuvi RAWv2 advertisements | 78 | 118 |
| Target RAWv2 advertisements | 37 | 80 |
| Other Ruuvi advertisements | 41 | 38 |
| Successfully decoded packets | 37 | 80 |
| Unique measurements | 22 | 24 |
| Duplicate measurements | 15 | 56 |
| Decoding errors | 0 | 0 |
| Target address mismatches | 0 | 0 |
| Observed buffer overwrites | 0 | 0 |
| Missing sequence numbers within observed sequences | 0 | 0 |
| Result | PASS | PASS |

Across both live tests:

- 117 target advertisements were successfully decoded.
- 46 unique measurements were identified within the
  respective test runs.
- 71 duplicate measurements were identified.
- 79 advertisements from other Ruuvi sensors were
  excluded by target sensor filtering.
- No decoding errors were reported.

The unique measurement total is the sum of the
individual test counters. It does not establish
uniqueness across both separate test runs.

The observed duplicate advertisements demonstrate
that received packet counts must not be interpreted
as counts of new sensor measurements.

No missing sequence numbers were reported within
the observed measurement sequences.

This does not establish that every transmitted BLE
advertisement was received.

#### Heap Memory Observations

Both live decoding tests produced identical
recorded heap observations.

| Parameter | Test 1 | Test 2 |
|---|---:|---:|
| Initial free heap (B) | 415312 | 415312 |
| Minimum sampled free heap (B) | 414912 | 414912 |
| Final free heap (B) | 415008 | 415008 |
| Maximum sampled reduction (B) | 400 | 400 |
| Final heap reduction (B) | 304 | 304 |

The maximum sampled reduction was approximately
0.096 percent of the initial free heap.

The measurements refer to the MicroPython heap
and do not include complete native BLE memory usage.

No buffer overwrites were reported during either
test. This observation does not establish safe
packet ownership under every possible production
workload or advertisement arrival rate.

The short test duration does not establish
long-term memory stability.

#### Acceptance Assessment

| Criterion | Result |
|---|---|
| Live RAWv2 payload reception | PASS |
| Application decoder operation | PASS |
| Successful decoding of received target packets | PASS |
| No reported decoding errors | PASS |
| Duplicate sequence detection | PASS |
| No observed buffer overwrites | PASS |

Result: PASS for preliminary live decoding.

### T15 - Sensor-Specific MAC Filtering

Sensor-specific filtering was exercised during the
30-second targeted scan and both 60-second live
decoding tests.

| Parameter | Targeted scan | Live test 1 | Live test 2 |
|---|---:|---:|---:|
| Target advertisements | 23 | 37 | 80 |
| Other Ruuvi advertisements | 17 | 41 | 38 |
| Target address mismatches | 0 | 0 | 0 |

Across the three separate test runs, 140 target
advertisements were recognized and 96 advertisements
from other Ruuvi sensors were excluded.

Acceptance criteria:

- Receive advertisements from the configured sensor.
- Distinguish the target from other Ruuvi devices.
- Verify matching BLE and embedded RAWv2 addresses.
- Report no target address mismatches during the tests.

All criteria were satisfied under the tested conditions.

Deliberately malformed advertisements and spoofed
sensor identities were not injected during these tests.

MAC filtering identifies the configured sensor but
does not provide cryptographic authentication.

Result: PASS for preliminary sensor filtering.

### Ruuvi Station Measurement Comparison

Decoded live measurements were compared with
readings displayed by Ruuvi Station for the
dedicated Pico Outdoor sensor.

| Measurement | Assessment |
|---|---|
| Temperature | Consistent |
| Relative humidity | Consistent |
| Atmospheric pressure | Consistent |
| Battery voltage | Consistent |

The comparison was performed using live observations
and Ruuvi Station display readings.

The readings were consistent within the limitations
of measurement timing and display precision.

The observations were not synchronized to an
independently verified identical RAWv2 payload.

This comparison therefore establishes preliminary
agreement between the decoded values and the
manufacturer's application, rather than a quantified
measurement error or calibrated accuracy result.

### Runtime Cleanup and Filesystem Verification

Bluetooth was deactivated after the temporary
live validation runs.

The Pico filesystem was verified using:

~~~powershell
python -m mpremote connect COM3 exec "import os; print('Filesystem:', os.listdir()); assert not os.listdir(), 'Unexpected persistent files'"
~~~

The recorded filesystem result was an empty list.

No persistent production application was installed.

Result: PASS.

### Live Validation Limitations

The completed tests establish preliminary live
sensor reception, identification, decoding and
filtering functionality.

At the conclusion of these preliminary tests, the
following areas remained pending:

- Production BLE receiver implementation.
- Local configuration of the physical sensor identity.
- Safe packet buffering and ownership management.
- Production measurement range validation.
- Production duplicate handling and freshness tracking.
- Sensor signal loss and automatic recovery.
- Outdoor reception range and installation testing.
- Simultaneous live decoding, DHT22 and display operation.
- Automatic startup and standalone power operation.
- Long-term runtime stability.

The temporary development scripts were used for
exploratory validation and are not production
receiver implementations.

### Live Validation Conclusion

| Test | Result |
|---|---|
| T13 - Dedicated RuuviTag activation | PASS |
| T14 - RAWv2 measurement decoding | PASS - preliminary live validation |
| T15 - MAC address filtering | PASS - preliminary live validation |

The results supported proceeding to production BLE
receiver development.

The subsequent production implementation and validation
results are documented in the following section.

## Production BLE Receiver Validation

Validation period: 2026-12-15 to 2026-12-16.

### Scope

The production receiver validation extends the earlier
independent decoder and preliminary live reception tests.

The tested implementation includes:

- Local target sensor configuration.
- Advertisement classification and MAC filtering.
- Bounded FIFO packet buffering.
- Payload ownership transfer.
- RAWv2 decoding outside the Bluetooth callback.
- Consecutive duplicate measurement handling.
- Reception timestamps and RSSI metadata.
- Diagnostic statistics.
- Bluetooth lifecycle management.
- IRQ handler resource cleanup.

The complete weather display application was not
installed or executed during these receiver tests.

### Source Files

| File | Purpose |
|---|---|
| [config.py](../src/config.py) | Receiver defaults and target MAC validation |
| [config_example.py](../src/config_example.py) | Public configuration template |
| [ble_receiver.py](../src/ble_receiver.py) | Classifier, packet queue and production receiver |
| [ruuvi_decoder.py](../src/ruuvi_decoder.py) | Independent RAWv2 decoder |
| [test_config.py](../tests/test_config.py) | Configuration unit tests |
| [test_ble_receiver.py](../tests/test_ble_receiver.py) | Receiver-related unit tests |
| [test_ruuvi_decoder.py](../tests/test_ruuvi_decoder.py) | Independent decoder unit tests |

The actual sensor identity is stored in the ignored
local configuration file src/config_local.py.

The physical sensor MAC address is intentionally
excluded from this report.

### Validation Environment

| Component | Configuration |
|---|---|
| Development host | Windows 11 |
| Desktop Python | 3.13.16 |
| Microcontroller | Raspberry Pi Pico 2 WH |
| Processor | RP2350 |
| Firmware | Pimoroni MicroPython 3.4.0 |
| MicroPython version | v1.29.0-2 |
| Firmware build date | 2026-08-31 |
| Programming utility | mpremote 1.29.0 |
| Serial port | COM3 |
| Sensor | Dedicated Pico Outdoor RuuviTag |
| Sensor location | Indoors near the Pico |
| Source access | Temporary mpremote mount |
| Scan mode | Continuous passive scanning |
| Scan interval | 30000 microseconds |
| Scan window | 30000 microseconds |
| Default queue capacity | 16 packets |
| Normal polling interval | 50 milliseconds |

Physical receiver tests did not initialize the
production display framebuffer or DHT22 acquisition
module.

### T29 - Desktop Python Automated Validation

The automated test suite uses synthetic advertisements,
simulated Bluetooth interfaces and an injectable clock.

Run the complete suite from the repository root:

~~~powershell
python -m unittest discover -s tests -v
~~~

#### Final Test Inventory

| Test group | Tests | Result |
|---|---:|---|
| Independent RAWv2 decoder | 15 | PASS |
| Configuration | 15 | PASS |
| Advertisement classifier | 22 | PASS |
| Packet queue | 15 | PASS |
| Receiver functional behavior | 22 | PASS |
| Receiver edge cases | 6 | PASS |
| Lifecycle failure handling | 6 | PASS |
| IRQ resource management | 6 | PASS |
| Total | 107 | PASS |

The final desktop regression completed all 107 tests
successfully in a reported 0.023 seconds.

Execution time is a host-side observation and is not
a MicroPython performance benchmark.

#### Configuration Validation

The 15 configuration tests cover:

- Default scan and polling parameters.
- Default queue capacity.
- Valid colon-separated MAC addresses.
- Lowercase hexadecimal input.
- Surrounding whitespace.
- Invalid input types and malformed addresses.
- Reserved all-zero and all-ones addresses.
- Rejection of the public placeholder.
- Valid, missing and incomplete local configuration.
- Invalid local configuration values.

The tests use synthetic configuration values and
simulated local configuration modules.

#### Advertisement Classifier Validation

The 22 classifier tests cover supported advertisement
structures, manufacturer identification, RAWv2 format
and payload length, target and non-target identities,
address consistency and malformed input.

The classifier is tested with synthetic advertisements
rather than requiring physical Bluetooth hardware.

#### Packet Queue Validation

The 15 queue tests cover:

- Empty and full queue states.
- Default and minimum queue capacity.
- Invalid capacities and payload offsets.
- FIFO ordering.
- Index wraparound.
- Repeated insertion and removal.
- Overflow rejection.
- Source buffer ownership.
- Independent consumer payload copies.
- Classifier-to-decoder data transfer.

The default queue has 16 usable entries and 17
physical payload storage slots.

A mixed workload of 5000 offered packets produced:

| Parameter | Result |
|---|---:|
| Offered packets | 5000 |
| Accepted packets | 1683 |
| Consumed packets | 1683 |
| Deliberately rejected packets | 3317 |
| Maximum queue occupancy | 16 |
| Final queue depth | 0 |

All accepted packets were consumed in the expected
FIFO order.

Additional tests completed 1000 push/pop iterations
and 100 full queue cycles.

#### Receiver Functional and Edge Case Validation

The functional and edge case tests cover:

- Inactive receiver construction.
- Continuous passive scan configuration.
- Idempotent startup and shutdown.
- Target sensor filtering.
- Reception metadata.
- Duplicate sequence rejection.
- Sequence rollover.
- Unavailable sequence handling.
- Malformed and unrelated advertisements.
- Diagnostic counter consistency.
- Queue overflow accounting.
- Statistics snapshot independence.
- Pending packet processing after shutdown.
- Late callback rejection.
- Clean receiver restart.
- Unexpected scan termination.
- Startup failure recovery.
- Decoder exception recovery.
- Protection of an already active external interface.

Before lifecycle failure handling was extended, the
95-test suite was executed in five shuffled orders.

All 475 test executions passed.

The later lifecycle and IRQ tests increased the
complete suite to 107 tests.

Python syntax validation also passed for all eight
production and test Python files in the tested inventory.

Result: PASS.

### T30 - MicroPython Compatibility

#### Initial Pre-flight

| Parameter | Recorded result |
|---|---|
| USB serial communication | PASS |
| Firmware identification | PASS |
| Initial free heap | 426912 bytes |
| Root filesystem entries | 0 |
| Bluetooth initially active | No |

#### Initial Compatibility Issue

The first production module compatibility test
identified a MicroPython import environment difference.

The firmware did not define the __package__ global.

Direct access to this global during local configuration
loading raised a NameError.

The initial configuration import and MAC conversion
checks had passed before this error occurred.

Initial compatibility result: PARTIAL PASS.

The failure interrupted the remaining compatibility
checks. The subsequent corrected test included runtime
cleanup verification.

#### Compatibility Correction

Package detection was changed from direct access to
__package__ to:

~~~python
globals().get("__package__")
~~~

One occurrence in config.py and two occurrences in
ble_receiver.py were updated.

This preserves package-relative desktop imports and
supports direct imports in the mounted MicroPython
source environment.

All 95 desktop tests available at that stage passed
after the correction.

#### Physical Compatibility Retest

| Validation item | Result |
|---|---|
| Configuration import | PASS |
| MAC address conversion | PASS |
| Local target configuration loading | PASS |
| Six-byte target identity | PASS |
| Receiver default configuration | PASS |
| RAWv2 decoder import | PASS |
| BLE receiver import | PASS |
| Queue construction and round trip | PASS |
| Inactive receiver construction | PASS |
| Initial diagnostic statistics | PASS |

| Heap checkpoint | Free heap (B) |
|---|---:|
| Initial test heap | 418112 |
| After module imports | 408016 |
| Before receiver construction | 408000 |
| With receiver constructed | 406304 |
| Final test heap | 407952 |
| Separate runtime cleanup | 426880 |

The observed receiver construction difference was
1696 bytes in this specific test context.

The difference includes receiver-related Python
objects and is not an isolated object size measurement.

The final cleanup confirmed Bluetooth inactive and
an empty Pico filesystem.

Result: PASS.

### T31 - Production BLE Live Reception

The actual production receiver was exercised using
temporary MicroPython development scripts.

The dedicated RuuviTag was configured locally.

Normal polling used a 50-millisecond interval.

#### Short Functional Reception Test

| Parameter | Result |
|---|---:|
| Test duration | 10.046 seconds |
| Total BLE advertisements | 223 |
| RAWv2 advertisements | 16 |
| Target advertisements | 8 |
| Other Ruuvi advertisements | 8 |
| Ignored advertisements | 207 |
| Successfully decoded packets | 8 |
| New measurements | 5 |
| Duplicate measurements | 3 |
| Queue high watermark | 1 |
| Final queue depth | 0 |

The test verified inactive construction, repeated
startup, live reception, controlled shutdown,
pending packet processing and repeated shutdown.

No malformed packets, address mismatches, unavailable
sequences, decoding errors, scan errors or queue
overflows were reported.

| Heap checkpoint | Free heap (B) |
|---|---:|
| Initial | 405344 |
| Bluetooth active | 405184 |
| Minimum sampled during reception | 404864 |
| Final | 404592 |

The final heap was lower than the minimum sampled
during reception. The reception minimum therefore
does not represent the minimum for the entire test.

Result: PASS.

#### 60-Second Continuous Reception Test

| Parameter | Result |
|---|---:|
| Test duration | 60.025 seconds |
| Total BLE advertisements | 1469 |
| RAWv2 advertisements | 85 |
| Target advertisements | 42 |
| Other Ruuvi advertisements | 43 |
| Ignored advertisements | 1384 |
| Successfully decoded packets | 42 |
| New measurements | 23 |
| Duplicate measurements | 19 |
| Queue high watermark | 1 |
| Final queue depth | 0 |

No malformed packets, address mismatches, unavailable
sequences, decoding errors, scan errors or queue
overflows were reported.

The observed measurement sequences were contiguous
from 3406 through 3428.

| Measurement parameter | Observed result |
|---|---|
| Temperature | 25.565 to 25.620 C |
| Relative humidity | 30.2975 to 30.495 percent |
| Atmospheric pressure | 1005.07 to 1005.13 hPa |
| Battery voltage | 3146 to 3150 mV |
| RSSI | -53 to -46 dBm |
| Average RSSI | -49.91 dBm |
| Minimum new measurement interval | 1270 ms |
| Maximum new measurement interval | 3866 ms |
| Average new measurement interval | 2570.05 ms |

#### Heap Observations

| Checkpoint | Free heap (B) |
|---|---:|
| Initial | 404064 |
| Bluetooth active | 403744 |
| 5 seconds | 403344 |
| 10 seconds | 403168 |
| 15 seconds | 403168 |
| 20 seconds | 403152 |
| 25 seconds | 403152 |
| 30 seconds | 403152 |
| 35 seconds | 403136 |
| 40 seconds | 403136 |
| 45 seconds | 403136 |
| 50 seconds | 403136 |
| 55 seconds | 403152 |
| Final after shutdown | 403136 |

The final sampled heap reduction was 928 bytes.

The observations establish functional reception and
bounded queue operation under the tested conditions.

They do not establish reception of every transmitted
advertisement or calibrated measurement accuracy.

Result: PASS.

### T32 - Queue Saturation and Recovery

The overflow test deliberately suspended application
polling while Bluetooth reception continued.

The purpose was to verify that the bounded queue
rejects incoming packets when full rather than
overwriting unread packets.

#### Synthetic Queue Saturation

| Parameter | Result |
|---|---:|
| Usable capacity | 16 |
| Accepted packets | 16 |
| Deliberately rejected packets | 5 |
| Maximum occupancy | 16 |
| Final depth after draining | 0 |

FIFO payload order, RSSI and reception timestamp
preservation were verified using synthetic data.

#### Physical Queue Saturation

| Elapsed time | Queue depth | Overflows |
|---|---:|---:|
| 5 seconds | 4 | 0 |
| 10 seconds | 8 | 0 |
| 15 seconds | 11 | 0 |
| 20 seconds | 15 | 0 |
| Approximately 25 seconds | 16 | 3 |
| End of fill phase | 16 | 5 |

At the end of the fill phase:

| Parameter | Result |
|---|---:|
| Total BLE advertisements | 606 |
| RAWv2 advertisements | 40 |
| Target advertisements | 21 |
| Other Ruuvi advertisements | 19 |
| Ignored advertisements | 566 |
| Queued target packets | 16 |
| Rejected target packets | 5 |
| Decoded packets | 0 |

All 16 queued packets were subsequently processed,
producing nine new measurements.

Normal polling was then resumed for approximately
15 seconds without resetting the receiver.

Five additional new measurements were accepted
during recovery.

#### Final Results

| Parameter | Result |
|---|---:|
| Total BLE advertisements | 895 |
| RAWv2 advertisements | 57 |
| Target advertisements | 29 |
| Other Ruuvi advertisements | 28 |
| Ignored advertisements | 838 |
| Successfully decoded packets | 24 |
| New measurements | 14 |
| Duplicate measurements | 10 |
| Deliberate queue overflows | 5 |
| Additional recovery overflows | 0 |
| Queue high watermark | 16 |
| Final queue depth | 0 |

The five intentional overflows satisfy the test
objective and are not unexpected receiver failures.

No other receiver error counters were incremented.

| Heap checkpoint | Free heap (B) |
|---|---:|
| Initial | 403968 |
| Minimum sampled during fill phase | 403552 |
| Final | 402864 |

The fill-phase minimum is not a measurement of
minimum heap across the complete test.

Synthetic testing verified exact FIFO preservation.
The physical test verified bounded occupancy,
overflow accounting, successful draining and
recovery without a receiver reset.

Result: PASS.

### T33 - Repeated Receiver Lifecycle

The same receiver instance was exercised through
five startup and shutdown cycles.

Each cycle used approximately 15 seconds of active
reception and two seconds of inactive time.

| Cycle | BLE advertisements | Target decoded | New | Duplicate |
|---|---:|---:|---:|---:|
| 1 | 334 | 10 | 6 | 4 |
| 2 | 360 | 11 | 6 | 5 |
| 3 | 330 | 12 | 7 | 5 |
| 4 | 373 | 10 | 6 | 4 |
| 5 | 375 | 12 | 6 | 6 |
| Total | 1772 | 55 | 31 | 24 |

All five cycles recorded a queue high watermark of
one and a final queue depth of zero.

No malformed packets, address mismatches, unavailable
sequences, decoding errors, scan errors or queue
overflows were reported.

Repeated shutdown did not change the final counters.

No additional measurements were returned after the
receiver was stopped and its queue drained.

#### Heap Observations

| Checkpoint | Free heap (B) |
|---|---:|
| Initial | 405088 |
| After cycle 1 | 404960 |
| After cycle 2 | 404960 |
| After cycle 3 | 404960 |
| After cycle 4 | 404960 |
| After cycle 5 | 404960 |
| After deleting receiver | 404944 |

The five post-cycle heap samples were identical.

Deleting the receiver did not produce the expected
increase in free heap.

The retained diagnostic objects and registered
Bluetooth IRQ handler required further investigation.

This observation motivated the later dedicated
resource diagnostics in T36.

The functional restart acceptance criteria were met.

Result: PASS for repeated receiver operation.

### T34 - 30-Minute Endurance Test

The production receiver was exercised continuously
for 30 minutes on the physical Pico.

This test was performed before the final lifecycle
failure handling and IRQ detachment refinements.

#### Test Configuration

| Parameter | Value |
|---|---:|
| Target duration | 1800000 ms |
| Recorded duration | 1800037 ms |
| Polling interval | 50 ms |
| Garbage collection interval | 5000 ms |
| Status reporting interval | 60000 ms |
| Queue capacity | 16 |

The temporary test script also checked decoded
temperature, humidity and pressure against broad
physical acceptance ranges.

These test assertions do not constitute an implemented
production measurement validation module.

#### Final Reception Results

| Parameter | Result |
|---|---:|
| Total BLE advertisements | 51357 |
| RAWv2 advertisements | 2524 |
| Target advertisements | 1276 |
| Other Ruuvi advertisements | 1248 |
| Ignored advertisements | 48833 |
| Successfully decoded packets | 1276 |
| New measurements | 695 |
| Duplicate measurements | 581 |
| Address mismatches | 0 |
| Malformed packets | 0 |
| Unavailable sequences | 0 |
| Decoding errors | 0 |
| Scan errors | 0 |
| Queue overflows | 0 |
| Queue high watermark | 2 |
| Final queue depth | 0 |

All received target packets were successfully decoded.

The new measurement and duplicate counters account
for all decoded packets.

Twenty-nine completed periodic status windows were
reported before the timed loop ended.

Every reported window contained new measurements.

The completed windows contained between 22 and 24
new measurements. The final unreported tail contained
24 additional new measurements.

#### Sequence Continuity

| Parameter | Result |
|---|---:|
| First observed sequence | 3870 |
| Last observed sequence | 4570 |
| Inclusive sequence span | 701 |
| Observed new measurements | 695 |
| Missing sequence values | 6 |
| Sequence discontinuities | 0 |
| Observed sequence coverage | 99.14 percent |

Sequence gaps were reported at the checkpoints
corresponding to 480, 840, 1020, 1260, 1440 and
1500 seconds.

The observed sequence coverage is not an RF packet
delivery ratio.

The test did not independently determine the cause
of the six missing sequence values.

No queue overflow or decoder error was recorded.

#### Measurement Timing and Signal Strength

| Parameter | Result |
|---|---:|
| Measured interarrival intervals | 694 |
| Minimum interval | 1270 ms |
| Maximum interval | 5147 ms |
| Average interval | 2592.17 ms |
| Minimum RSSI | -57 dBm |
| Maximum RSSI | -46 dBm |
| Average RSSI | -51.77 dBm |

#### Latest Accepted Measurement

| Parameter | Result |
|---|---:|
| Measurement sequence | 4570 |
| Temperature | 25.86 C |
| Relative humidity | 29.665 percent |
| Atmospheric pressure | 1004.76 hPa |
| Battery voltage | 3132 mV |
| Transmit power | 4 dBm |
| Movement counter | 16 |
| RSSI | -54 dBm |

#### Heap Observations

| Checkpoint | Free heap (B) |
|---|---:|
| Initial | 403472 |
| Bluetooth active | 403344 |
| Minimum sampled after garbage collection | 402784 |
| Final | 402896 |
| Maximum sampled reduction | 688 |
| Final reduction | 576 |
| Separate runtime cleanup | 426880 |

The minimum sampled heap was approximately 0.17
percent below the initial heap measurement.

Periodic status report heap values were not
necessarily sampled immediately after garbage
collection.

The post-GC minimum and periodic status samples
must therefore not be treated as identical
measurement contexts.

No clear cumulative heap decline was established
during the recorded endurance test.

The test does not prove complete memory leak absence,
and does not include the full production application.

Result: PASS.

### T35 - Lifecycle Failure Handling

Review of the receiver shutdown implementation
identified a need for more robust cleanup when
Bluetooth scan termination or deactivation fails.

The receiver was updated to:

- Attempt deactivation even if scan stopping fails.
- Verify that Bluetooth actually becomes inactive.
- Count lifecycle failures.
- Retain ownership when cleanup fails.
- Permit subsequent cleanup retries.
- Preserve the original startup exception.

If both scan stopping and deactivation fail,
the deactivation exception takes precedence during
shutdown.

Six additional desktop tests were implemented.

| Test scenario | Result |
|---|---|
| Scan stop failure counted | PASS |
| Deactivation failure and retry | PASS |
| Deactivation refusal detected | PASS |
| Combined shutdown failures counted | PASS |
| Original startup error preserved after scan stop failure | PASS |
| Original startup error preserved after deactivation failure | PASS |

The complete desktop test suite increased from
95 to 101 tests.

All 101 tests passed in the recorded regression.

The failure scenarios were simulated using an
injectable Bluetooth test interface.

Physical firmware fault injection was not performed.

The recovery model assumes exclusive receiver
ownership of Bluetooth while cleanup is outstanding.

Result: PASS.

### T36 - IRQ Reference Retention Diagnostics

The repeated lifecycle test identified an unexpected
heap observation after deleting a stopped receiver.

A dedicated physical diagnostic investigated whether
the Bluetooth IRQ handler retained the receiver
through its registered bound method.

Three separate five-cycle diagnostic groups were
performed.

#### Group A - Construction Without Startup

Receivers were constructed, stopped and deleted
without starting Bluetooth reception.

| Parameter | Free heap (B) |
|---|---:|
| Group baseline | 407856 |
| Released heap checkpoint, each cycle | 407456 |
| Group final | 407712 |
| Baseline-to-final reduction | 144 |
| First-to-last released checkpoint difference | 0 |

No progressive retained heap reduction was observed
across the five released checkpoints.

#### Group B - Startup and Shutdown Without IRQ Detachment

Each receiver was started, polled for approximately
three seconds, stopped and deleted.

| Parameter | Result |
|---|---:|
| Group baseline heap | 407712 B |
| First constructed receiver heap | 406080 B |
| Released heap checkpoint, each cycle | 405904 B |
| Group final heap | 406160 B |
| Baseline-to-final reduction | 1552 B |
| First-to-last released checkpoint difference | 0 B |
| New measurements | 8 |

The most recently registered receiver appeared to
remain referenced after shutdown and deletion.

The observation did not indicate accumulation of
all previously created receiver instances.

#### Explicit IRQ Detachment

The inactive Bluetooth interface accepted:

~~~python
ble.irq(None)
~~~

| Checkpoint | Free heap (B) |
|---|---:|
| Before explicit detachment | 406288 |
| After explicit detachment | 407840 |
| Observed recovered heap | 1552 |

The recovered heap difference matched the observed
Group B baseline-to-final reduction.

#### Group C - Startup, Shutdown and Explicit IRQ Detachment

The receiver lifecycle test was repeated with
explicit IRQ detachment before receiver deletion.

| Parameter | Result |
|---|---:|
| Group baseline heap | 407648 B |
| Constructed receiver heap | 406016 B |
| Stopped receiver heap | 405840 B |
| Released heap checkpoint, each cycle | 407392 B |
| Group final heap | 407648 B |
| Baseline-to-final reduction | 0 B |
| New measurements | 8 |

The final heap returned to the group baseline.

#### Diagnostic Assessment

The observations provide strong evidence that the
registered bound IRQ handler retained the most
recently registered receiver.

The retained reference was released after explicit
IRQ detachment.

Heap differences are indirect observations and
are affected by diagnostic objects and runtime
allocation context.

The measured differences are not exact isolated
receiver object sizes.

The separate runtime cleanup recorded 426880 bytes
of free heap, Bluetooth inactive and an empty
Pico filesystem.

Result: PASS for diagnostic identification.

### T37 - IRQ Cleanup and Resource Regression

#### Production Correction

The receiver shutdown implementation was updated
to detach its IRQ handler after verified Bluetooth
deactivation.

Ownership is released only after successful
resource cleanup.

If IRQ detachment fails, ownership is retained
so that cleanup can be retried.

This design assumes that no external Bluetooth
consumer takes over during outstanding cleanup.

The receiver is not intended to preserve arbitrary
handlers registered by other consumers on an
inactive Bluetooth interface.

#### Automated IRQ Resource Tests

Six additional tests were introduced.

| Test scenario | Result |
|---|---|
| IRQ detachment and idempotent shutdown | PASS |
| IRQ handler restoration on restart | PASS |
| IRQ detachment failure and retry | PASS |
| Original startup error preserved during failed IRQ cleanup | PASS |
| Active external Bluetooth owner preserved | PASS |
| Pending packet processing after IRQ detachment | PASS |

The complete automated suite increased to 107 tests.

#### Initial Regression and Test Correction

The first complete regression after introducing
IRQ detachment produced 106 successful tests and
one test error.

The existing late-advertisement test attempted to
invoke the simulated Bluetooth handler after
successful shutdown.

The handler was now correctly detached, so the
simulated interface no longer had a callable
handler.

Initial regression result: PARTIAL PASS.

The test was corrected to retain the original
callback reference before shutdown, verify that
the registered handler was detached, and invoke
the saved callback directly.

The corrected test verified that a late callback
does not modify receiver statistics or enqueue
another packet after shutdown.

This is a simulated late-callback scenario. It
does not establish that the physical firmware
delivers callbacks after IRQ detachment.

The correction modified the test only.

All 107 tests passed after the test correction.

#### Physical Resource Regression

Two warm-up cycles were followed by ten measured
receiver construction, startup, shutdown and
deletion cycles.

Each cycle included approximately five seconds
of active reception and a 500-millisecond settling
period.

No external IRQ detachment was used.

| Cycle | BLE advertisements | Target decoded | New |
|---|---:|---:|---:|
| 1 | 143 | 4 | 2 |
| 2 | 131 | 4 | 2 |
| 3 | 153 | 3 | 2 |
| 4 | 130 | 4 | 3 |
| 5 | 144 | 2 | 2 |
| 6 | 141 | 4 | 2 |
| 7 | 149 | 4 | 2 |
| 8 | 138 | 4 | 3 |
| 9 | 143 | 4 | 3 |
| 10 | 156 | 4 | 3 |
| Total | 1428 | 37 | 24 |

Thirteen duplicate measurements were recorded.

Every measured cycle had a queue high watermark
of one and a final queue depth of zero.

No unexpected receiver errors or queue overflows
were reported.

#### Resource Regression Heap Observations

| Checkpoint | Cycle 1 (B) | Cycles 2-10 (B) |
|---|---:|---:|
| Before receiver construction | 406176 | 406080 |
| Receiver constructed | 404512 | 404416 |
| Receiver stopped | 404352 | 404256 |
| Receiver deleted | 406048 | 405952 |
| Observed recovered heap | 1696 | 1696 |

| Additional checkpoint | Free heap (B) |
|---|---:|
| Initial test heap | 406448 |
| After warm-up cycles | 406256 |
| Released heap after each warm-up | 406128 |
| Final test heap | 406080 |
| Separate runtime cleanup | 426880 |

The first-to-last released checkpoint difference
was 96 bytes.

The final heap was 176 bytes below the post-warm-up
baseline.

All released checkpoints from measured cycles
two through ten were identical.

The within-cycle difference of 128 bytes between
the before-construction and released checkpoints
is not a cumulative per-cycle loss.

The released checkpoints were sampled inside the
test helper. Before-cycle and final checkpoints
were sampled after the helper returned.

These different execution contexts must be
considered when comparing heap values.

The regression demonstrated successful receiver
resource release without external IRQ detachment.

The results do not prove absence of all possible
long-term memory leaks.

Result: PASS.

### T38 - Final Production Receiver Regression

The refined receiver implementation underwent a
final five-minute continuous reception test and
three restart regression cycles.

The same receiver instance was used throughout.

#### Acceptance Criteria

- Successful startup and shutdown.
- Idempotent repeated startup and shutdown.
- Live target measurement reception.
- No unexpected receiver errors.
- No queue overflows.
- No empty completed reporting windows.
- Consistent diagnostic counter accounting.
- Empty queue after final draining.
- Bluetooth inactive after shutdown.
- Receiver resource release without external cleanup.

#### Test Configuration

| Parameter | Value |
|---|---:|
| Continuous reception duration | 300 seconds |
| Restart cycles | 3 |
| Reception duration per restart | 10 seconds |
| Polling interval | 50 ms |
| Garbage collection interval | 5000 ms |
| Continuous reporting interval | 60 seconds |
| Restart reporting interval | 5 seconds |

The temporary test also checked temperature,
humidity and pressure against broad physical
acceptance ranges.

#### Five-Minute Reception Checkpoints

| Elapsed time | BLE advertisements | Target packets | New measurements | Reported heap (B) |
|---|---:|---:|---:|---:|
| 60 seconds | 1797 | 44 | 24 | 399376 |
| 120 seconds | 3575 | 84 | 46 | 399680 |
| 180 seconds | 5432 | 127 | 69 | 400528 |
| 240 seconds | 7141 | 169 | 93 | 399952 |

All four completed reporting windows contained
new measurements.

The final tail contained 22 additional new
measurements.

The final tail is not treated as an independently
timed complete reporting window.

#### Continuous Reception Results

| Parameter | Result |
|---|---:|
| Total BLE advertisements | 9139 |
| RAWv2 advertisements | 413 |
| Target advertisements | 209 |
| Other Ruuvi advertisements | 204 |
| Ignored advertisements | 8726 |
| Successfully decoded packets | 209 |
| New measurements | 115 |
| Duplicate measurements | 94 |
| Address mismatches | 0 |
| Malformed packets | 0 |
| Unavailable sequences | 0 |
| Decoding errors | 0 |
| Scan errors | 0 |
| Queue overflows | 0 |
| Queue high watermark | 1 |
| Final queue depth | 0 |

The observed new measurement rate was approximately
23 measurements per minute.

The reciprocal rate is approximately 2.61 seconds
per measurement. It is not a directly measured
average interarrival interval.

#### Latest Continuous Reception Measurement

| Parameter | Result |
|---|---:|
| Measurement sequence | 35490 |
| Temperature | 25.315 C |
| Relative humidity | 31.76 percent |
| Atmospheric pressure | 997.59 hPa |
| Battery voltage | 3108 mV |
| RSSI | -58 dBm |

#### Restart Regression Results

| Parameter | Restart 1 | Restart 2 | Restart 3 |
|---|---:|---:|---:|
| BLE advertisements | 282 | 376 | 366 |
| RAWv2 advertisements | 14 | 12 | 14 |
| Target advertisements | 8 | 7 | 7 |
| Other Ruuvi advertisements | 6 | 5 | 7 |
| Ignored advertisements | 268 | 364 | 352 |
| Successfully decoded packets | 8 | 7 | 7 |
| New measurements | 4 | 5 | 4 |
| Duplicate measurements | 4 | 2 | 3 |
| Queue high watermark | 1 | 1 | 1 |
| Final queue depth | 0 | 0 | 0 |
| Latest sequence | 35494 | 35499 | 35503 |

All three restart cycles completed successfully.

Each restart produced new measurements during its
completed reporting window.

No malformed packets, address mismatches, unavailable
sequences, decoding errors, scan errors or queue
overflows were reported.

Sequence gaps across intentionally inactive periods
are not interpreted as receiver failures.

#### Final Regression Aggregate

| Parameter | Result |
|---|---:|
| Successful test sessions | 4/4 |
| Total BLE advertisements | 10163 |
| Target advertisements | 231 |
| Successfully decoded target packets | 231 |
| New measurements | 128 |
| Duplicate measurements | 103 |
| Unexpected receiver errors | 0 |
| Queue overflows | 0 |
| Maximum queue occupancy | 1 |

The new measurement total is the sum of the
individual session counters.

It does not establish historical uniqueness
across separate receiver sessions.

#### Final Regression Heap Observations

| Checkpoint | Continuous test (B) | Each restart (B) |
|---|---:|---:|
| Before startup | 404672 | 404576 |
| Bluetooth active | 404560 | 404464 |
| Minimum sampled post-GC heap | 404144 | 404208 |
| After shutdown | 404480 | 404384 |
| Before-to-after reduction | 192 | 192 |

All three restart cycles produced identical
sampled heap observations.

Periodic status report heap values were sampled
in a different allocation context and are not
directly comparable with post-GC minimum samples.

#### Final Receiver Release

| Checkpoint | Free heap (B) |
|---|---:|
| Initial test heap with receiver | 404928 |
| Before receiver deletion | 404816 |
| After receiver deletion | 406352 |
| Observed recovered heap | 1536 |
| Separate runtime cleanup | 426880 |

The increase in free heap after receiver deletion
supports successful IRQ reference cleanup.

The measured increase is not an exact isolated
receiver object size.

Bluetooth was inactive after cleanup.

The Pico filesystem remained empty.

All 107 desktop tests passed after the physical
regression.

Result: PASS.

### Production Receiver Diagnostic Accounting

The following accounting relationships were
verified at quiescent test checkpoints:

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

The deliberate queue saturation test is expected
to contain nonzero overflow counts.

Normal reception, endurance and final regression
tests reported no queue overflows.

Live statistics snapshots are not guaranteed to
be atomic across all fields.

### Runtime Cleanup and Configuration Protection

Physical receiver validation used temporary
development scripts and a temporary source mount.

No persistent application files were installed.

A separate runtime cleanup check can be performed
from the repository root:

~~~powershell
python -m mpremote connect COM3 exec "import os, gc, bluetooth; gc.collect(); print('Filesystem:', os.listdir()); print('Bluetooth active:', bluetooth.BLE().active()); print('Free heap:', gc.mem_free()); assert not os.listdir(); assert not bluetooth.BLE().active()"
~~~

The recorded final cleanup state was:

| Parameter | Result |
|---|---|
| Pico filesystem | Empty |
| Bluetooth active | No |
| Free MicroPython heap | 426880 bytes |
| Temporary host test scripts | Removed |
| Private configuration ignored by Git | Yes |
| Private configuration tracked by Git | No |

The eight existing reusable hardware and decoder
diagnostics remain available.

The additional production receiver physical tests
were performed using temporary development scripts.

Their results are retained in this report, but
those temporary scripts are not additional
version-controlled reusable diagnostics.

### Production Receiver Validation Limitations

The completed validation establishes component-level
functionality under the tested conditions.

The following limitations remain:

- The 30-minute endurance test preceded the final
  lifecycle and IRQ cleanup refinements.
- The refined implementation was subsequently
  tested through resource regression, five-minute
  reception and three restart cycles.
- A complete 30-minute endurance retest of the
  refined implementation was not performed.
- Lifecycle failure injection was performed using
  simulated desktop Bluetooth interfaces.
- Arbitrary physical firmware failure behavior
  was not tested.
- Heap observations do not establish complete
  memory leak absence or native BLE memory usage.
- The queue was not tested as a general-purpose
  multithreaded or arbitrary hard IRQ queue.
- MAC filtering does not provide authentication.
- Outdoor reception range was not tested.
- Application-level signal loss recovery and
  freshness monitoring remain unimplemented.
- Simultaneous production DHT22 acquisition,
  BLE decoding and display rendering remain
  untested.
- Standalone power operation, automatic startup
  and long-term complete application operation
  remain pending.
- Calibrated measurement accuracy was not verified.

### Production Receiver Validation Conclusion

| Test | Result |
|---|---|
| T29 - Desktop automated validation | PASS |
| T30 - MicroPython compatibility | PASS |
| T31 - Live reception | PASS |
| T32 - Queue saturation and recovery | PASS |
| T33 - Repeated receiver lifecycle | PASS |
| T34 - 30-minute endurance | PASS |
| T35 - Lifecycle failure handling | PASS |
| T36 - IRQ retention diagnostics | PASS |
| T37 - IRQ cleanup and resource regression | PASS |
| T38 - Final production receiver regression | PASS |

The production BLE receiver, local configuration,
advertisement classifier, bounded packet queue,
RAWv2 decoder integration, consecutive duplicate
handling and Bluetooth resource cleanup have
passed component-level validation.

T14 and T15 are accepted for the implemented
production receiver functionality.

The complete production application remains
under development.

The next implementation stage is the production
DHT22 acquisition module.

## Production DHT22 Acquisition Validation

Validation date: 2026-12-17.

This section records the production DHT22 acquisition
validation and simultaneous operation with the
production BLE receiver.

Earlier diagnostic and BLE-only results are retained
without replacing their historical test counts.

### T39 - Desktop DHT22 Automated Validation

| Test group | Tests |
| --- | ---: |
| Initialization | 8 |
| Configuration | 8 |
| Scheduling | 10 |
| Measurement data | 5 |
| Communication errors | 8 |
| Unexpected exceptions | 6 |
| Recovery | 5 |
| Tick wraparound | 4 |
| Statistics | 4 |
| Instance isolation | 2 |
| **Total** | **60** |

The permanent tests use injected clocks and simulated
DHT22 sensors. They do not require physical hardware.

The complete desktop regression contains:

| Module | Tests |
| --- | ---: |
| BLE receiver | 77 |
| Configuration | 22 |
| DHT22 acquisition | 60 |
| RAWv2 decoder | 15 |
| **Total** | **174** |

All 174 tests passed the final Windows regression.

Passing unit tests do not establish complete branch
coverage or physical hardware coverage.

### T40 - Measurement Interval Boundary Correction

The initial scheduler accepted excessively long
measurement intervals.

On the target MicroPython firmware, the tick period was
1073741824 ms and the maximum positive tick difference
was 536870911 ms.

An interval at or beyond the half-period could prevent
subsequent scheduled measurements.

A maximum configured interval of 3600000 ms was added.

The corrected implementation accepts the minimum,
default and maximum supported intervals and rejects
values outside the supported range.

Two initial automated source-edit attempts failed
because their replacement anchors were not unique.
Neither failed attempt wrote production files.

The corrected source-edit procedure validated exact
anchors and prepared all changes before writing.

The subsequent 25-test temporary functional regression
and 114-test permanent regression passed.

### T41 - MicroPython Compatibility and Recovery

The target firmware reported:

- Pimoroni firmware version 3.4.0.
- MicroPython v1.29.0-2.
- Raspberry Pi Pico 2 W target.
- Native machine, DHT and monotonic timing interfaces.

An initial compatibility test used an incorrect
configuration constant name and stopped with an
ImportError. The test was corrected without modifying
production behavior.

The corrected tests verified native sensor construction,
startup timing, recurring intervals, wraparound behavior,
independent snapshots and simulated acquisition.

A separate native DHT driver probe used an injected
buffer reader to generate valid and invalid checksums.

The invalid checksum produced an exact plain
`Exception` with arguments `("checksum error",)`.

The production module was corrected to handle this
specific native error in addition to `OSError`.

The subsequent 21-case MicroPython validation passed,
including recovery through the native DHT driver with
the injected buffer reader.

The original buffer reader was restored after testing.

These compatibility and fault injection tests did not
perform physical DHT22 measurements.

Repeated simulated acquisition and resource lifecycle
tests were also completed before physical validation.

### T42 - Standalone Physical DHT22 Validation

#### Initial Failed Run

The initial standalone production test completed
40 attempts without a successful measurement.

The production module handled the communication
failures without an unhandled exception.

The operator subsequently identified disconnected
sensor wires.

The connections were restored and the same test was
executed again without modifying production software.

#### Successful Retest

| Metric | Initial run | Retest |
| --- | ---: | ---: |
| Attempts | 40 | 40 |
| Successful measurements | 0 | 40 |
| Communication failures | 40 | 0 |

The successful retest is accepted. The initial failed
run remains part of the diagnostic history.

### T43 - Combined DHT22 and BLE Physical Validation

Both production acquisition modules were executed
together on the physical Pico.

The display framebuffer was not initialized.

#### Combined Test Configuration

| Phase | Duration | DHT22 interval |
| --- | ---: | ---: |
| CO01 normal acquisition | 120 s | 10 s |
| CO02 minimum interval | 120 s | 2 s |
| CO03 endurance | 1800 s | 10 s |
| CO04 lifecycle cycle 1 | 20 s | 10 s |
| CO05 lifecycle cycle 2 | 20 s | 10 s |
| CO06 lifecycle cycle 3 | 20 s | 10 s |

The planned active test duration was 2100 seconds.

The complete device test took approximately 35 minutes
and 23 seconds, including lifecycle overhead.

#### Combined Physical Results

| Phase | DHT22 successful | BLE advertisements | New Ruuvi measurements | Result |
| --- | ---: | ---: | ---: | --- |
| CO01 | 12 | 5395 | 47 | PASS |
| CO02 | 59 | 5522 | 46 | PASS |
| CO03 | 180 | 74252 | 692 | PASS |
| CO04 | 2 | 831 | 8 | PASS |
| CO05 | 2 | 850 | 8 | PASS |
| CO06 | 2 | 862 | 8 | PASS |
| **Total** | **257** | **87712** | **809** | **PASS** |

All 257 DHT22 attempts succeeded.

The minimum interval phase completed 59 attempts.
Scheduling uses actual attempt start times rather
than forcing a fixed number of measurements.

No catch-up attempts were required or performed.

All six phases passed their predefined acceptance
criteria.

#### Combined Error and Queue Statistics

| Metric | Result |
| --- | ---: |
| DHT22 communication errors | 0 |
| DHT22 range errors | 0 |
| DHT22 early attempt errors | 0 |
| Invalid Ruuvi measurements | 0 |
| BLE decoding errors | 0 |
| BLE queue overflows | 0 |
| Maximum queue high watermark | 2 |
| Queue capacity | 16 |
| Empty reported measurement windows | 0 |

Diagnostic counter accounting passed.

The maximum observed queue utilization was 12.5 percent.

#### Acquisition Timing

| Metric | CO01 | CO02 | CO03 |
| --- | --- | --- | --- |
| DHT22 acquisition duration | 271-273 ms | 271-274 ms | 271-273 ms |
| Mean Ruuvi measurement gap | 2542 ms | 2598 ms | 2602 ms |
| Queue high watermark | 1 | 1 | 2 |
| Estimated missing sequences | 0 | 1 | 9 |

The synchronous DHT22 acquisition did not cause an
observed queue overflow or loss of acquisition
functionality under the tested conditions.

### T44 - Combined Thirty-Minute Endurance Validation

The continuous CO03 phase completed 180 successful
DHT22 measurements and 692 new RuuviTag measurements.

#### Recorded Measurement Checkpoints

| Elapsed minutes | DHT22 successful | New Ruuvi measurements |
| --- | ---: | ---: |
| 5 | 30 | 116 |
| 10 | 60 | 231 |
| 15 | 90 | 347 |
| 20 | 120 | 462 |
| 25 | 150 | 576 |
| 30, final result | 180 | 692 |

The final row is the phase completion result rather
than a separate periodic report.

Each five-minute interval produced 30 DHT22 measurements
and approximately 114 to 116 new RuuviTag measurements.

#### Sequence Reception Assessment

The endurance phase received 692 new measurements with
nine estimated missing sequence values.

The estimated sequence reception ratio was 692/701,
or approximately 98.72 percent.

The earlier BLE-only endurance test received 695/701,
or approximately 99.14 percent.

These are separate observations under different test
conditions. Their difference does not establish a
causal effect from DHT22 acquisition.

BLE advertisement delivery is not guaranteed.

#### Endurance Heap Observations

| Checkpoint | Free heap, bytes |
| --- | ---: |
| Active start | 395648 |
| 5 minutes | 395264 |
| 10 minutes | 395088 |
| 15 minutes | 395104 |
| 20 minutes | 395088 |
| 25 minutes | 395104 |
| Before final stop | 395040 |

The sampled free heap reduction from active start to
final stop was 608 bytes, approximately 0.154 percent.

The reported observations stabilized after the initial
portion of the test.

The observations do not establish the instantaneous
maximum allocation or prove absence of all memory leaks.

### T45 - Combined Resource Lifecycle and Final Regression

Each physical phase created fresh acquisition module
instances and stopped the BLE receiver before returning.

| Phase | Free heap after function return |
| --- | ---: |
| CO01 | 398304 |
| CO02 | 398304 |
| CO03 | 398304 |
| CO04 | 398304 |
| CO05 | 398304 |
| CO06 | 398288 |

The first-to-last difference was 16 bytes.

No progressive resource retention was evident in these
sampled observations.

The lifecycle cycles restarted the acquisition modules,
not the complete Pico power supply.

#### Final Acceptance

| Check | Result |
| --- | --- |
| Physical phases | 6/6 PASS |
| Combined DHT22 measurements | 257/257 PASS |
| Counter consistency | PASS |
| Sampled heap trend | PASS |
| Bluetooth inactive after cleanup | PASS |
| Pico filesystem empty | PASS |
| Independent cleanup free heap | 426880 bytes |
| Desktop regression | 174/174 PASS |
| Source integrity | 6/6 PASS |
| Private configuration protection | PASS |
| Device, cleanup and regression exit codes | 0, 0, 0 |

### Cross-Platform Development Validation

The intermediate production DHT22 revision was cloned
and validated on Ubuntu 24.04 LTS.

The Ubuntu environment used Python 3.12.3 and an isolated
virtual environment with mpremote 1.29.0.

The intermediate 114-test regression passed.

The private configuration was transferred separately,
remained ignored by Git and was functionally validated.

The Pico was not enumerated by the Ubuntu USB host.
Several cable and port combinations were attempted.

A charge-only cable was suspected but not conclusively
identified as the cause.

Physical validation continued on Windows using the
previously working USB connection.

The final 174-test revision has been validated on
Windows. Its complete Ubuntu regression remains pending.

### Production DHT22 Validation Limitations

The completed validation does not establish:

- Absolute accuracy against a calibrated reference.
- Unlimited memory stability.
- Guaranteed reception of every BLE advertisement.
- Complete production display and button integration.
- Standalone boot and power interruption recovery.
- Final device power consumption.
- Final application-level measurement validation.

The production DHT22 acquisition and combined BLE
operation are accepted for the next development stage.

Measurement validation was the next implementation priority
at the conclusion of the DHT22 validation stage.
Its completed validation is documented below.

## Production Measurement Validation

Validation date: 2026-12-17.

This section records the production measurement validation
stage. Earlier test counts remain historical results
and are not replaced with the latest regression count.

### T46 - Desktop Measurement Validation

| Test class | Tests | Result |
| --- | --- | --- |
| TestDHT22Validation | 16 | PASS |
| TestRuuviValidation | 27 | PASS |
| TestValidationIntegration | 8 | PASS |
| Total validation tests | 51 | PASS |
| Additional configuration tests | 2 | PASS |

Coverage includes:

- Valid environmental measurements and inclusive boundaries.
- Out-of-range values and incorrect data types.
- Missing and unavailable required fields.
- NaN, infinities and boolean values.
- Required RAWv2 format and reception metadata.
- Optional RAWv2 fields.
- Input dictionary preservation.
- Official RAWv2 test vector integration.
- Decoded unavailable measurement rejection.
- Independent sensor validation.
- Repeated validation and timestamp wraparound values.

Timestamp tests verify structural acceptance only.
They do not establish freshness calculation correctness.

### T47 - Native MicroPython Validation

| Parameter | Result |
| --- | --- |
| Simulated assertions | 243/243 PASS |
| Physical measurements required | No |
| Production validation module | PASS |
| RAWv2 decoder integration | PASS |

The native test exercised the production module on
the physical Pico using synthetic measurements and
the official RAWv2 test vector.

### T48 - Repeated Validation Resource Test

| Parameter | Result |
| --- | --- |
| Warm-up cycles | 100 |
| Measured batches | 10 |
| Cycles per measured batch | 1000 |
| Validation calls per cycle | 4 |
| Measured validation calls | 40000 |
| Elapsed time | 7321 ms |
| Initial free heap | 398592 bytes |
| Minimum sampled free heap | 398512 bytes |
| Final free heap | 398512 bytes |
| Net free heap reduction | 80 bytes |
| Validation errors | 0 |

Each cycle exercised accepted and rejected measurements
for both sensor types.

| Completed calls | Free heap after garbage collection |
| --- | --- |
| 0 | 398592 bytes |
| 4000 | 398512 bytes |
| 8000 | 398512 bytes |
| 12000 | 398512 bytes |
| 16000 | 398512 bytes |
| 20000 | 398512 bytes |
| 24000 | 398512 bytes |
| 28000 | 398512 bytes |
| 32000 | 398512 bytes |
| 36000 | 398512 bytes |
| 40000 | 398512 bytes |

The measured execution time includes assertions,
garbage collection and diagnostic output.

The sampled heap stabilized after the first batch.
This observation does not establish the absence of all
possible memory leaks or measure transient allocation peaks.

### T49 - Combined Physical Measurement Validation

Both production acquisition modules and their respective
validation functions operated simultaneously on the Pico.

| Parameter | Result |
| --- | --- |
| Configured test duration | 120 seconds |
| Accepted DHT22 measurements | 12 |
| Rejected DHT22 measurements | 0 |
| Accepted RuuviTag measurements | 48 |
| Rejected RuuviTag measurements | 0 |
| Total accepted measurements | 60 |
| DHT22 acquisition errors | 0 |
| BLE advertisements received | 3998 |
| Decoded target packets | 84 |
| Duplicate measurements | 36 |
| BLE decoding errors | 0 |
| BLE scan errors | 0 |
| Queue overflows | 0 |
| Queue high-water mark | 1 of 16 |

| Elapsed time | Accepted DHT22 | Accepted RuuviTag |
| --- | --- | --- |
| 30 seconds | 3 | 13 |
| 60 seconds | 6 | 24 |
| 90 seconds | 9 | 36 |
| Final | 12 | 48 |

The physical test required at least 11 accepted DHT22
measurements and 20 accepted RuuviTag measurements,
with no rejected measurements or specified acquisition
and receiver errors.

All acceptance criteria were satisfied.

Initial, minimum sampled and final free heap were
395872 bytes during the active physical test.

### T50 - Cleanup and Complete Regression

| Parameter | Result |
| --- | --- |
| Independent baseline heap | 426880 bytes |
| Independent cleanup heap | 426880 bytes |
| Pico filesystem | Empty |
| Bluetooth after cleanup | Inactive |
| Temporary host test file | Removed |
| Source integrity | 7/7 PASS |
| Windows regression | 227/227 PASS |
| Windows regression time | 0.024 seconds |
| Private configuration | Protected |

### Current Automated Test Inventory

| Test module | Tests |
| --- | --- |
| BLE receiver | 77 |
| Configuration | 24 |
| DHT22 acquisition | 60 |
| RAWv2 decoder | 15 |
| Measurement validation | 51 |
| Total | 227 |

### Measurement Validation Limitations

The completed validation does not establish:

- Absolute sensor accuracy against a calibrated reference.
- Full application-level state update behavior.
- Preservation of the last valid measurement in application state.
- Freshness status transitions and timestamp age calculations.
- Display framebuffer coexistence with the complete application.
- Standalone boot, power recovery or long-term application stability.
- Final device power consumption.

The latest 227-test regression was performed on Windows.
The corresponding Ubuntu regression remains pending.

The physical validation duration was intentionally limited
to two minutes. Earlier acquisition and receiver endurance
tests remain part of the validation history.

The complete application will receive additional
integration, recovery and endurance testing.

Independent sensor state management and freshness
monitoring are the next development priorities.

## Planned Display Power-Saving Validation

The display must automatically become blank after
five minutes without button interaction.

Pressing any of the four physical display buttons
must restore visible display output and restart
the five-minute inactivity timer.

Sensor acquisition must continue while the display
is blanked.

Backlight shutdown is the initial implementation
approach. Complete display controller shutdown
has not been selected or validated.

### T26 - Display Inactivity Timeout

Planned acceptance criteria:

- Display output is initially visible.
- Display remains visible during the inactivity period.
- Display becomes blank after approximately 300 seconds
  without button interaction.
- Button interaction restarts the inactivity timer.
- Repeated timeout cycles operate without restarting
  the Pico.

The exact timing tolerance will be defined during
implementation.

Status: Pending.

### T27 - Display Wake-Up

Each physical button must be tested independently.

| Button | Expected behavior | Status |
|---|---|---|
| A | Restore display and restart timer | Pending |
| B | Restore display and restart timer | Pending |
| X | Restore display and restart timer | Pending |
| Y | Restore display and restart timer | Pending |

The display must return to the blanked state after
another five-minute inactivity period.

Repeated wake-up cycles must not require a device
restart or sensor reinitialization.

The interaction between wake-up and future button
navigation functions remains to be defined.

Status: Pending.

### T28 - Sensor Acquisition During Display Blanking

Planned acceptance criteria:

- DHT22 measurements continue while the display is blank.
- BLE reception and RAWv2 decoding continue.
- Sensor freshness monitoring remains operational.
- The latest available measurements are displayed
  after wake-up.
- No manual sensor or Bluetooth restart is required.

The power-saving benefit will be measured separately
as part of T22 current consumption validation.

Status: Pending.
