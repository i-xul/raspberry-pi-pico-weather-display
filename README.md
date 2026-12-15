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

**Under active development - hardware validation and RAWv2 decoder completed.**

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

Production application development and long-term
reliability testing remain pending.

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
differences attributable to measurement timing and
display precision.

The comparison was not an exact same-packet comparison
of every displayed measurement.

### Remaining Integration Work

The live tests used temporary development scripts.
The production BLE receiver module has not yet been
implemented.

Remaining work includes:

- Production BLE receiver implementation.
- Safe packet buffering and ownership management.
- Local sensor configuration.
- Measurement validation and freshness monitoring.
- Signal loss and recovery testing.
- Outdoor reception range testing.
- Long-term reliability validation.

The Pico filesystem remained empty after testing.

The physical sensor MAC address is intentionally
excluded from the public repository.

See [Testing](docs/testing.md) for detailed validation
results and [Architecture](docs/architecture.md) for
the planned production implementation.

## Planned Features

- Indoor and outdoor weather dashboard.
- Temperature and relative humidity measurements.
- Atmospheric pressure from RuuviTag.
- RuuviTag battery voltage and signal strength.
- Sensor-specific MAC address filtering.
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
