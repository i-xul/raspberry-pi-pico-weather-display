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

**Under active development.**

Initial hardware validation has been completed. Application
development and long-term reliability testing are pending.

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

| Test | Result |
|---|---|
| MicroPython firmware | Passed |
| USB programming interface | Passed |
| Bluetooth LE initialization | Passed |
| Bluetooth LE advertisement reception | Passed |
| Ruuvi RAWv2 packet detection | Passed |
| Physical display operation | Passed |
| DHT22 measurements | 10/10 successful |
| DHT22 and display integration | 10/10 successful |
| Full system integration | 57/60 successful DHT22 readings |
| Sensor failure recovery | Passed |

During the full system integration test, the DHT22 power
connection was accidentally disconnected, causing three
measurement timeouts. Normal operation resumed automatically
after reconnecting the power supply.

The system received 12,744 BLE advertisements during the
integration test without a software crash.

Approximately 263 KiB of MicroPython heap memory remained
available with the display, DHT22 and Bluetooth LE initialized.

The original 60/60 integration test acceptance criterion was
not met due to the accidental power disconnection.

The dedicated RuuviTag intended for this project has not yet
been activated.

## Planned Features

- Indoor and outdoor weather dashboard.
- Temperature and relative humidity measurements.
- Atmospheric pressure from RuuviTag.
- RuuviTag battery voltage and signal strength.
- Sensor-specific MAC address filtering.
- Measurement freshness monitoring.
- Sensor error indicators.
- Display brightness control.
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
| diagnostics/ | Hardware validation and diagnostic scripts |
| docs/ | Technical documentation |
| docs/images/ | Hardware photographs and diagrams |
| tools/ | Development and deployment utilities |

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

The RuuviTag decoding and sensor freshness monitoring concepts
are based on experience gained from the following project:

https://github.com/i-xul/raspberry-pi-zero-weather-dashboard

This project is a separate, standalone implementation targeting
the Raspberry Pi Pico platform.

## License

MIT License. See [LICENSE](LICENSE) for details.
