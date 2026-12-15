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
| T14 | Ruuvi RAWv2 measurement decoding | PASS - preliminary live validation |
| T15 | MAC address filtering | PASS - preliminary live validation |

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

Production BLE receiver implementation, local sensor
configuration, packet ownership management, signal
loss recovery and outdoor reception testing remain
pending.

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
| T14 | Ruuvi RAWv2 measurement decoding | PASS - preliminary live validation |
| T15 | MAC address filtering | PASS - preliminary live validation |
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

Production receiver integration, long-term stability,
standalone power operation, display power saving and
final mechanical reliability remain to be validated.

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

Remaining production validation:

- Production BLE receiver implementation.
- Local sensor configuration and packet ownership.
- Physical measurement range validation.
- Production duplicate measurement handling.
- Sensor freshness monitoring.
- Integration with the display and DHT22 measurements.
- Long-term production runtime stability.

T14 result: PASS for independent decoder and preliminary
live measurement decoding validation.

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

The following areas remain pending:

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

The results support proceeding to production BLE
receiver development.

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
