# Raspberry Pi Pico Weather Display

A standalone weather display based on the Raspberry Pi Pico 2 WH,
MicroPython, a DHT22 temperature and humidity sensor, a RuuviTag
Bluetooth LE sensor, and a Pimoroni Pico Display Pack 2.0.

## Project Goals

- Fully standalone operation.
- No external server dependencies.
- No Wi-Fi or internet connection required.
- Local indoor temperature and humidity measurements.
- Direct reception of RuuviTag Bluetooth LE advertisements.
- Automatic recovery from temporary sensor failures.
- Low power consumption and compact hardware.
- Automatic startup after power loss.

## Project Status

**Under active development - hardware validation, RAWv2 decoder and production BLE receiver completed.**

Preliminary hardware validation and short-duration integration
testing have been completed successfully.

All seven reusable hardware diagnostic scripts have passed
their respective functional validation tests.

The Ruuvi RAWv2 decoder has been implemented and validated
on both desktop Python and MicroPython. A dedicated decoder
diagnostic script has also passed validation on the Pico.

The dedicated RuuviTag has been activated and identified.
Live BLE reception, RAWv2 measurement decoding and
sensor-specific MAC filtering have passed preliminary
validation using temporary test scripts.

The production BLE receiver has now been implemented and
validated on both desktop Python and the physical Pico.

The receiver includes sensor-specific filtering, bounded
FIFO packet buffering, duplicate measurement handling,
diagnostic counters and explicit Bluetooth lifecycle
management.

The automated desktop test suite contains 107 passing
unit tests.

Production receiver validation includes continuous live
reception, deliberate queue overflow testing, repeated
start and stop cycles, a 30-minute endurance test,
lifecycle fault injection and final hardware regression
testing.

The production DHT22 acquisition module is implemented
and validated together with the production BLE receiver.
Production measurement validation is also implemented
and validated. Sensor state management,
freshness monitoring, display rendering, user input,
power-saving behavior and complete standalone application
integration remain under development.

Long-term reliability testing of the complete application
remains pending.

<img src="docs/images/pico-weather-display-assembly.jpg" width="600" alt="Raspberry Pi Pico weather display prototype with external Grove DHT22 sensor">

*Physical weather display prototype.*

## Hardware

| Component | Description |
|---|---|
| Microcontroller | Raspberry Pi Pico 2 WH |
| Processor | RP2350 |
| Memory | 520 KB SRAM |
| Flash | 4 MB |
| Display | Pimoroni Pico Display Pack 2.0 |
| Resolution | 320 x 240 IPS LCD |
| Indoor sensor | Grove DHT22 / AM2302 |
| Outdoor sensor | RuuviTag, Bluetooth LE |
| Planned power supply | Apple 5 W USB power adapter |

## Hardware Validation

All seven reusable diagnostic scripts have been validated
on the physical development hardware.

| Test | Result |
|---|---|
| MicroPython firmware and USB interface | PASS |
| Required runtime module imports | 6/6 successful |
| Physical display operation | PASS |
| Standalone DHT22 measurements | 10/10 successful |
| Passive BLE scanning | 379 advertisements in 10 seconds |
| Ruuvi RAWv2 detection | 20 matching advertisements in 30 seconds |
| DHT22 and display integration | 10/10 successful |
| Initial full system integration | 57/60 successful - PARTIAL PASS |
| Sensor failure recovery | PASS |
| Full system integration retest | 60/60 successful - PASS |

### Full System Integration Retest

| Parameter | Recorded result |
|---|---:|
| Measurement phase duration | 300.0 seconds |
| Successful DHT22 measurements | 60/60 |
| Failed DHT22 measurements | 0 |
| DHT22 success rate | 100 percent |
| BLE advertisements received | 5,585 |
| Ruuvi RAWv2 advertisements detected | 216 |
| Initial free heap | 267,760 bytes |
| Minimum observed free heap | 267,632 bytes |
| Final free heap | 267,712 bytes |
| Maximum observed heap reduction | 128 bytes |
| Final observed heap reduction | 48 bytes |

Approximately 261 KiB of MicroPython heap remained available
after the full integration retest.

The free heap remained stable at every reported measurement
checkpoint during the five-minute measurement phase.

<img src="docs/images/system-integration-test.jpg" width="600" alt="Physical weather display during simultaneous DHT22 measurements and Bluetooth reception">

*Full system integration test in progress at cycle 9 of 60.*

### Initial Integration Test and Recovery

During the initial integration test, the DHT22 power
connection was accidentally disconnected, causing three
measurement timeouts.

Normal operation resumed automatically after reconnecting
the sensor power lead.

The initial test received 12,744 BLE advertisements
without a software crash.

The subsequent integration retest achieved the original
acceptance criterion of 60 successful DHT22 measurements
without errors.

Both test runs are retained in the testing documentation.

### Validation Limitations

The current results establish preliminary hardware
functionality and short-duration integration behavior.

Long-term stability, calibrated measurement accuracy,
power consumption and permanent connector retention
have not yet been established.

Ruuvi RAWv2 advertisement detection and independent
payload decoding have been validated.

Live BLE measurement decoding and sensor-specific MAC
address filtering have subsequently been validated
using temporary test scripts.

Integration into the production application remains
pending. The dedicated RuuviTag is currently located
indoors near the Pico for controlled development testing.

Outdoor reception range and long-term reliability
have not yet been validated.

See [Hardware Validation and Testing](docs/testing.md)
for detailed measurements, historical results and the
remaining validation plan.

See [Hardware Diagnostics](diagnostics/README.md)
for reproducible diagnostic procedures.


## RAWv2 Decoder Validation

The hardware-independent RAWv2 decoder is implemented in
`src/ruuvi_decoder.py`.

The decoder was adapted from the related Raspberry Pi Zero
weather dashboard project with the original project owner's
permission and verified for MicroPython compatibility.

Supported measurements and metadata include:

- Temperature and relative humidity.
- Atmospheric pressure.
- Battery voltage and transmit power.
- Three-axis acceleration.
- Movement counter.
- Measurement sequence number.
- Embedded MAC address.

The decoder handles malformed payloads, unsupported data
formats and unavailable measurement values according to
the RAWv2 protocol specification.

### Software Test Results

| Parameter | Recorded result |
|---|---:|
| Desktop Python version | 3.13.16 |
| MicroPython version | v1.29.0-2 |
| Windows unit tests | 15/15 passed |
| Pico functional tests | 15/15 passed |
| Failed functional tests | 0 |
| Repeated payload decodes | 1,000 |
| Repeated decoding test duration | 1,678 ms |
| Observed decoder import heap reduction | 1,760 bytes |
| Initial free heap during repeated decoding | 412,464 bytes |
| Minimum sampled free heap | 412,464 bytes |
| Final free heap | 412,464 bytes |
| Maximum sampled heap reduction | 0 bytes |
| Persistent Pico filesystem entries after testing | 0 |

All reported heap checkpoints during the repeated decoding
test remained unchanged.

The recorded execution time includes test assertions,
garbage collection and diagnostic output. It is not an
isolated decoder performance benchmark.

The heap measurements do not establish peak allocation
requirements or the absence of long-term memory leaks.

### Reproducing the Decoder Tests

Run the desktop unit tests from the repository root:

~~~powershell
python -m unittest discover -s tests -p "test_ruuvi_decoder.py" -v
~~~

Run the MicroPython decoder diagnostic:

~~~powershell
python -m mpremote connect COM3 mount src run diagnostics/ruuvi_decoder_test.py
~~~

The mount-based diagnostic loads the decoder from the
development computer without installing persistent
application files on the Pico.

No active RuuviTag is required for these decoder tests.

See the [official Ruuvi RAWv2 specification](https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2)
for the protocol definition and official test vectors.

Live sensor reception and decoding have subsequently
been validated with the dedicated RuuviTag.

## Live RuuviTag Validation

The dedicated RuuviTag, named Pico Outdoor in the
Ruuvi Station application, has been activated and
successfully identified by the Pico.

The sensor is intentionally located indoors near the
Pico during development.

### Targeted BLE Reception

A 30-second passive BLE scan confirmed:

- 1,229 received BLE advertisements.
- 40 Ruuvi RAWv2 advertisements.
- 23 advertisements from the configured target sensor.
- 17 advertisements from other Ruuvi sensors.
- Zero target address mismatches.
- Matching BLE and embedded RAWv2 MAC addresses.
- Correct manufacturer ID and 24-byte RAWv2 payloads.
- Successful Bluetooth shutdown after the test.

### Live Measurement Decoding

Two separate 60-second tests validated live reception
and decoding using the implemented RAWv2 decoder.

| Measurement | Test 1 | Test 2 |
|---|---:|---:|
| Total BLE advertisements | 2670 | 2604 |
| Ruuvi RAWv2 advertisements | 78 | 118 |
| Target sensor advertisements | 37 | 80 |
| Other Ruuvi advertisements | 41 | 38 |
| Successfully decoded target packets | 37 | 80 |
| Unique measurements | 22 | 24 |
| Duplicate measurements | 15 | 56 |
| Decoding errors | 0 | 0 |
| Target address mismatches | 0 | 0 |
| Observed buffer overwrites | 0 | 0 |
| Missing sequence numbers within observed sequences | 0 | 0 |
| Result | PASS | PASS |

All 117 received target packets were successfully
decoded across the two test runs.

The second test received 24 consecutive measurement
sequence numbers without observed gaps.

### Memory Observations

Both 60-second tests produced identical sampled
MicroPython heap results.

| Parameter | Result |
|---|---:|
| Initial free heap | 415312 bytes |
| Minimum sampled free heap | 414912 bytes |
| Final free heap | 415008 bytes |
| Maximum sampled reduction | 400 bytes |
| Final heap reduction | 304 bytes |

These short-duration observations do not establish
long-term memory stability or instantaneous peak
memory consumption.

### Ruuvi Station Comparison

Decoded temperature, humidity, pressure and battery
voltage were compared with measurements displayed
by the Ruuvi Station application during the second
live test.

The observed values were consistent within small
differences compatible with measurement timing and
display precision.

The comparison was not an exact same-packet comparison
of every displayed measurement.

### Remaining Integration Work

The preliminary live tests used temporary development
scripts rather than the production receiver.

The production receiver has subsequently been implemented
and validated separately, as described below.

Outdoor reception range, signal loss recovery and
complete application reliability remain to be validated.

The Pico filesystem remained empty after testing.

The physical sensor MAC address is intentionally
excluded from the public repository.

## Production Bluetooth LE Receiver

The production receiver is implemented in
[`src/ble_receiver.py`](src/ble_receiver.py).

It provides a reusable MicroPython-compatible interface
for receiving measurements from a dedicated RuuviTag
without requiring Wi-Fi, an external server or an
internet connection.

### Implemented Receiver Features

- Continuous passive Bluetooth LE scanning.
- Scan interval and scan window defined in the configuration module.
- Bluetooth advertisement structure validation.
- Ruuvi manufacturer and RAWv2 format identification.
- Target sensor filtering using both the Bluetooth
  advertisement address and the embedded RAWv2 MAC address.
- Preallocated FIFO packet buffering.
- A default queue capacity of 16 packets.
- Rejection and counting of incoming packets when the
  queue is full.
- RAWv2 decoding outside the Bluetooth event handler.
- Consecutive duplicate measurement sequence detection.
- Measurement sequence rollover support.
- Rejection of unavailable measurement sequence values.
- RSSI and monotonic reception timestamps.
- Diagnostic counters and queue utilization statistics.
- Explicit Bluetooth ownership management.
- Repeatable receiver startup and shutdown.
- Lifecycle error handling and cleanup retry support.
- Bluetooth IRQ handler reference cleanup.

MAC address filtering identifies the intended sensor but
does not provide cryptographic authentication.

### Default Receiver Configuration

| Parameter | Default |
|---|---:|
| Scan duration | Continuous |
| Scan interval | 30 ms |
| Scan window | 30 ms |
| Active scanning | Disabled |
| Queue capacity | 16 packets |
| Recommended polling interval | 50 ms |

The configuration is defined in
[`src/config.py`](src/config.py).

### Local Sensor Configuration

The target RuuviTag MAC address must be configured locally.

From the repository root in PowerShell:

```powershell
if (-not (Test-Path -LiteralPath src/config_local.py)) {
    Copy-Item src/config_example.py src/config_local.py
}
```

Edit `src/config_local.py` and replace the example MAC
address with the address of the intended RuuviTag.

The public template is available in
[`src/config_example.py`](src/config_example.py).

The example address is a placeholder and is intentionally
rejected by the configuration validator.

The local configuration file is excluded from Git.
Do not publish the actual sensor MAC address or raw
diagnostic data containing that address.

### Receiver Validation

| Validation stage | Result |
|---|---|
| Desktop automated unit tests | 107/107 PASS |
| MicroPython compatibility | PASS |
| Live target sensor reception | PASS |
| RAWv2 decoding | PASS |
| FIFO queue behavior | PASS |
| Deliberate queue overflow and recovery | PASS |
| Repeated receiver startup and shutdown | PASS |
| 30-minute endurance test | PASS |
| Simulated lifecycle failure handling | PASS |
| IRQ reference cleanup validation | PASS |
| Final five-minute hardware regression | PASS |
| Final three restart regression cycles | PASS |

### Endurance Test

A 30-minute continuous reception test was completed before
the final lifecycle and IRQ cleanup refinements.

| Metric | Result |
|---|---:|
| BLE advertisements received | 51,357 |
| RAWv2 advertisements | 2,524 |
| Target sensor packets | 1,276 |
| Successfully decoded packets | 1,276 |
| New measurements | 695 |
| Consecutive duplicate measurements | 581 |
| Missing measurement sequence values | 6 |
| Queue overflows | 0 |
| Scan errors | 0 |
| Decode errors | 0 |
| Maximum queue occupancy | 2/16 |

The observed measurement sequence coverage was approximately
99.14 percent over the sequence range received during
the test.

This is not a measurement of total radio packet delivery
efficiency. The cause of the six missing sequence values
was not independently established.

### Final Hardware Regression

The refined receiver was subsequently validated using a
five-minute continuous reception test and three additional
restart cycles.

| Metric | Continuous test | Restart cycles | Total |
|---|---:|---:|---:|
| BLE advertisements | 9,139 | 1,024 | 10,163 |
| Target packets | 209 | 22 | 231 |
| Successfully decoded packets | 209 | 22 | 231 |
| New measurements | 115 | 13 | 128 |
| Duplicate measurements | 94 | 9 | 103 |
| Queue overflows | 0 | 0 | 0 |
| Scan errors | 0 | 0 | 0 |
| Decode errors | 0 | 0 | 0 |

Maximum queue occupancy was one packet out of the
configured capacity of 16.

All three restart cycles produced identical sampled
heap measurements.

Deleting the stopped receiver object increased the observed
free heap by 1,536 bytes in the final regression test.
This is not an isolated measurement of receiver object size.

A separate post-test runtime check confirmed:

- Bluetooth inactive.
- Empty Pico filesystem.
- 426,880 bytes of free MicroPython heap.

These observations support successful resource cleanup
under the tested conditions but do not prove the absence
of all possible memory leaks.

### Reproducing the Automated Tests

From the repository root:

```powershell
python -m unittest discover -s tests -v
```

The desktop test suite uses simulated Bluetooth interfaces
and synthetic advertisements. A physical RuuviTag or Pico
is not required for these tests.

Physical reception and resource behavior have been
validated separately on the Pico.

See [Testing](docs/testing.md) for detailed test results
and [Architecture](docs/architecture.md) for the receiver
design and application integration.

### Remaining Application Development

- Independent sensor state management.
- Measurement freshness monitoring.
- Display rendering.
- Button handling and RGB status indication.
- Display inactivity timeout and wake-up behavior.
- Complete application integration.
- Automatic startup.
- Signal loss and recovery validation.
- Outdoor reception range testing.
- Standalone long-term reliability testing.

The production BLE receiver has been validated as an
individual application component. The complete standalone
weather display application is not yet ready for deployment.

## Production DHT22 Acquisition

The production indoor sensor module is implemented in
[`src/dht22_sensor.py`](src/dht22_sensor.py).

The `DHT22Sensor` class provides scheduled temperature
and humidity measurements through the native MicroPython
DHT22 driver. It operates independently of the Bluetooth
receiver and does not require network connectivity.

### DHT22 Configuration

| Parameter | Value |
| --- | --- |
| Sensor | Grove DHT22 / AM2302 |
| Data GPIO | GP2 |
| Supply voltage | 3.3 V |
| Initial stabilization delay | 2 seconds |
| Default measurement interval | 10 seconds |
| Minimum measurement interval | 2 seconds |
| Maximum measurement interval | 3600 seconds |

Measurements are scheduled from the actual start of
each attempt. Missed intervals do not cause catch-up
measurements.

Expected communication failures are counted without
terminating acquisition. Both native `OSError` failures
and the verified MicroPython checksum exception are
handled. Unexpected exceptions remain visible to the
application.

Polling does not sleep while waiting for the next
scheduled measurement. Physical acquisition itself is
synchronous and occupied approximately 271 to 274 ms
during successful combined hardware validation.

### DHT22 and Combined Sensor Validation

| Validation | Result |
| --- | --- |
| Permanent DHT22 unit tests | 60/60 PASS |
| Complete desktop regression | 174/174 PASS |
| Standalone physical DHT22 measurements | 40/40 PASS |
| Combined physical sensor phases | 6/6 PASS |
| Combined DHT22 measurements | 257/257 PASS |
| Received BLE advertisements | 87,712 |
| New RuuviTag measurements | 809 |
| BLE queue overflows | 0 |
| Maximum observed queue utilization | 2/16 |
| Continuous combined endurance test | 30 minutes |
| Independent cleanup free heap | 426,880 bytes |

The combined test included normal acquisition, the minimum
DHT22 measurement interval, a continuous endurance test,
and three fresh sensor-module lifecycle cycles.

No DHT22 communication errors, measurement range errors,
early measurement attempts, BLE decoding errors or queue
overflows were observed in the successful combined test.

The earlier failed standalone hardware run is retained
in the validation history. All 40 attempts failed while
sensor connections were loose. Reconnecting the wires
restored 40 successful measurements without changing
production software.

## Production Measurement Validation

The hardware-independent validation module is implemented
in `src/validation.py`.

Both production acquisition modules provide measurements
to sensor-specific validation functions before future
application state updates.

### Measurement Acceptance Rules

| Parameter | DHT22 | RuuviTag |
| --- | --- | --- |
| Temperature | -40 to 80 C | -40 to 85 C |
| Relative humidity | 0 to 100 % | 0 to 100 % |
| Atmospheric pressure | Not applicable | 300 to 1200 hPa |
| Measurement sequence | Not applicable | 0 to 65534 |
| RSSI | Not applicable | -127 to 20 dBm |
| Monotonic reception timestamp | Required | Required |

All configured range boundaries are inclusive.

Required measurements must be numeric and within their
configured ranges. Boolean values, unavailable values,
NaN, infinities and incorrect data types are rejected.

The RuuviTag validator also requires RAWv2 data format 5.

### Validation Interface

The module provides `validate_dht22(measurement)` and
`validate_ruuvi(measurement)`.

Both functions return `(True, None)` for accepted
measurements or `(False, reason)` for rejected measurements.

Validation does not modify the supplied dictionary or
maintain persistent sensor state.

### Validation Results

| Validation | Result |
| --- | --- |
| Permanent validation unit tests | 51/51 PASS |
| Configuration unit tests | 24/24 PASS |
| Complete Windows regression | 227/227 PASS |
| Native MicroPython assertions | 243/243 PASS |
| Repeated validation calls | 40000 PASS |
| Physical DHT22 validation | 12/12 PASS |
| Physical RuuviTag validation | 48/48 PASS |
| Rejected physical measurements | 0 |
| Combined physical validation duration | 120 seconds |

The repeated validation test completed in 7321 ms.
Free heap decreased by 80 bytes after garbage collection
and remained unchanged across subsequent sampled batches.

The physical validation test maintained 395872 bytes of
free heap at all sampled checkpoints.

Independent cleanup restored the original 426880 bytes
of free heap.

These results demonstrate successful component-level
validation, not complete standalone application validation.

Independent sensor state management and freshness
monitoring remain the next development priorities.

### Current Automated Test Inventory

| Test module | Tests |
| --- | ---: |
| BLE receiver | 77 |
| Configuration | 24 |
| DHT22 acquisition | 60 |
| RAWv2 decoder | 15 |
| Measurement validation | 51 |
| **Total** | **227** |

Run the complete desktop test suite from the repository root:

```shell
python -m unittest discover -s tests -v
```

### Next Application Development Stage

Production DHT22 acquisition and simultaneous production
BLE reception have now been validated.

The next development stage is independent sensor state management,
followed by
freshness monitoring, display rendering, button handling,
display power saving and complete standalone application
integration.

The successful combined sensor test did not initialize
the display framebuffer. Full production application
integration remains pending.

See [system architecture](docs/architecture.md),
[validation results](docs/testing.md), and
[diagnostic documentation](diagnostics/README.md)
for implementation details and recorded limitations.

## Planned Features

- Indoor and outdoor weather dashboard.
- Temperature and relative humidity measurements.
- Atmospheric pressure from RuuviTag.
- RuuviTag battery voltage and signal strength.
- Measurement freshness monitoring.
- Sensor error indicators.
- Display brightness control.
- Automatic display blanking after five minutes of inactivity.
- Display wake-up using any of the four physical buttons.
- A renewed five-minute display timeout after button interaction.
- Continuous sensor acquisition while the display is blanked.
- Button-based navigation.
- Automatic startup.
- Long-term stability testing.

## System Architecture

```mermaid
flowchart TD
    DHT[DHT22 Indoor Sensor] -->|GPIO| PICO[Raspberry Pi Pico 2 WH]
    RUUVI[RuuviTag Outdoor Sensor] -->|Bluetooth LE| PICO
    PICO -->|SPI| LCD[Pico Display Pack 2.0]
    USB[5V USB Power Supply] --> PICO
```

The device is designed to operate independently of external
servers, network infrastructure and Venus OS installations.

## Repository Structure

| Directory | Purpose |
|---|---|
| src/ | MicroPython application source code |
| tests/ | Automated software tests |
| diagnostics/ | Hardware and MicroPython runtime diagnostic scripts |
| docs/ | Technical documentation |
| docs/images/ | Hardware photographs and diagrams |
| tools/ | Development and deployment utilities |

## Documentation

| Document | Description |
|---|---|
| [Architecture](docs/architecture.md) | Application architecture, implemented modules, data flow and planned runtime behavior |
| [Hardware](docs/hardware.md) | Components, hardware modifications and memory observations |
| [Wiring](docs/wiring.md) | GPIO allocation, electrical connections and wiring photographs |
| [Installation](docs/installation.md) | Development environment, firmware and device setup |
| [Testing](docs/testing.md) | Hardware and software validation, recorded results and future test plan |
| [Hardware Diagnostics](diagnostics/README.md) | Reusable diagnostic scripts, execution instructions and troubleshooting |
| [Changelog](CHANGELOG.md) | Project development history |

## Development Environment

- Windows 11
- VSCodium
- PowerShell
- Git
- GitHub CLI
- Python
- mpremote
- Pimoroni MicroPython firmware

## Related Project

The RAWv2 decoder and its original unit tests were adapted
from the following project:

https://github.com/i-xul/raspberry-pi-zero-weather-dashboard

Source provenance is documented in the adapted Python files.
The original project owner authorized reuse under the MIT
license for this implementation.

The decoder has been adapted for MicroPython compatibility
and independently validated on the Pico platform.

Sensor validation and freshness monitoring concepts also
draw on experience gained from the related project.

This project remains a separate, standalone implementation
targeting the Raspberry Pi Pico platform. It does not depend
on the existing weather dashboard or its services.

## License

MIT License. See [LICENSE](LICENSE) for details.
