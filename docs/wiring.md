# Wiring and GPIO Connections

## Overview

The Pimoroni Pico Display Pack 2.0 is mounted directly onto
the Raspberry Pi Pico 2 WH GPIO headers.

The Grove DHT22 sensor requires three additional connections:
power, ground and a digital data signal.

Physical modifications to the GPIO headers provide access
to these connections without an additional expansion board.

## Display GPIO Allocation

The following connections are used by the Pimoroni
Pico Display Pack 2.0 (PIM580).

| Function | Pico signal | Physical pin |
|---|---|---:|
| RGB LED red | GP6 | 9 |
| RGB LED green | GP7 | 10 |
| RGB LED blue | GP8 | 11 |
| Button A | GP12 | 16 |
| Button B | GP13 | 17 |
| Button X | GP14 | 19 |
| Button Y | GP15 | 20 |
| LCD data/command | GP16 | 21 |
| LCD chip select | GP17 | 22 |
| LCD SPI clock | GP18 | 24 |
| LCD SPI MOSI | GP19 | 25 |
| LCD backlight | GP20 | 26 |
| LCD tearing effect | GP21 | 27 |
| LCD reset | RUN | 30 |
| Regulated power supply | 3V3 OUT | 36 |

The display also uses ground connections through the
remaining GPIO header pins.

GP2 is not reserved by the display and is used for
the external DHT22 sensor.

Physical pin 36 must retain its original connection
to the display while providing the additional 3.3 V
branch for the DHT22 sensor.

The GPIO allocation is based on the PIM580 schematic.
Button and RGB LED operation remain subject to
functional validation.

## DHT22 Wiring

| Grove wire color | Signal | Pico connection | Physical pin |
|---|---|---|---:|
| Yellow | SIG | GP2 | 4 |
| White | NC | Not connected | - |
| Red | VCC | 3V3 OUT | 36 |
| Black | GND | GND | 3 |

The DHT22 operates from the regulated 3.3 V output of the Pico.

The data signal uses GPIO GP2, which corresponds to physical
header pin 4.

GPIO numbers and physical header pin numbers are not interchangeable.

## Wiring Diagram

```mermaid
flowchart LR
    subgraph PICO["Raspberry Pi Pico 2 WH"]
        P36["Pin 36 - 3V3 OUT"]
        P3["Pin 3 - GND"]
        P4["Pin 4 - GP2"]
    end

    subgraph SENSOR["Grove DHT22 / AM2302"]
        VCC["VCC"]
        GND["GND"]
        SIG["SIG"]
        NC["NC - Not connected"]
    end

    BRANCH(("3.3 V branch"))
    LCD["Pico Display Pack 2.0"]

    P36 --- BRANCH
    BRANCH ---|Original header connection| LCD
    BRANCH ---|Red| VCC
    P3 ---|Black| GND
    P4 ---|Yellow| SIG

    linkStyle 0,1,2 stroke:#e53935,stroke-width:2px
    linkStyle 3 stroke:#777777,stroke-width:2px
    linkStyle 4 stroke:#d4a017,stroke-width:2px
```

The diagram illustrates the modified connections only.
It does not represent every electrical connection between
the Pico and the display.

## GPIO Header Modifications

### Physical Pin 3 - GND

The ground pin was bent sideways to allow direct connection
of the black Grove jumper wire.

Other ground connections remain available through the
unmodified display header pins.

### Physical Pin 4 - GP2

The GP2 pin was bent sideways to allow direct connection
of the yellow Grove jumper wire.

GP2 is used exclusively for DHT22 communication in the
current project configuration.

### Physical Pin 36 - 3V3 OUT

Physical pin 36 remains in its original position because
the display requires access to the regulated 3.3 V supply.

An additional conductive branch was attached to the pin
to provide a separate connection for the DHT22 power wire.

The original pin remains available to the display connector.

Both connections share the same regulated 3.3 V supply.

The additional branch must be mechanically secure and
electrically insulated from adjacent pins.

Particular attention must be paid to:

- Physical pin 35: ADC_VREF.
- Physical pin 37: 3V3_EN.

## Grove Sensor Module

The Grove DHT22 module contains an AM2302 temperature and
humidity sensor mounted on a small printed circuit board.

Two surface-mounted components were visually identified:

| Reference | Component | Verification status |
|---|---|---|
| R1 | Resistor | Value and circuit connection not verified |
| C1 | Capacitor | Value and circuit connection not verified |

No external pull-up resistor or decoupling capacitor was
added during the initial hardware tests.

The sensor operated successfully with the existing module
components and the 3.3 V supply.

## MicroPython GPIO Configuration

The DHT22 sensor is initialized as follows:

```python
from machine import Pin
import dht

sensor = dht.DHT22(Pin(2))
```

A measurement is performed using:

```python
sensor.measure()

temperature = sensor.temperature()
humidity = sensor.humidity()
```

The minimum measurement interval is two seconds.

Initial diagnostic tests used a five-second interval.

## Bluetooth LE Sensor Connection

The RuuviTag does not require a physical connection to
the Raspberry Pi Pico.

Measurements are received wirelessly through Bluetooth
LE advertisements.

The RuuviTag is independently battery-powered.

No Bluetooth pairing or external network connection is
required for advertisement reception.

## Power Distribution

The planned system power source is a 5 V USB adapter.

```mermaid
flowchart TD
    USB["Apple 5 W USB adapter - 5 V / 1 A"]
    PICO["Raspberry Pi Pico 2 WH"]
    REG["Onboard 3.3 V regulator"]
    LCD["Pico Display Pack 2.0"]
    DHT["Grove DHT22"]
    BAT["Independent battery"]
    RUUVI["RuuviTag"]

    USB --> PICO
    PICO --> REG
    REG --> LCD
    REG --> DHT
    BAT --> RUUVI
    RUUVI -.->|Bluetooth LE| PICO
```

The final system current consumption has not yet been
measured.

## Pre-Power Inspection

Before connecting USB power after hardware modifications:

- Verify the Grove connector signal assignments.
- Verify continuity of the 3.3 V branch.
- Verify continuity of the DHT22 ground connection.
- Check for unintended shorts between power and ground.
- Check the modified pins against adjacent header pins.
- Confirm that the display is correctly aligned.
- Ensure that unused conductors are insulated.
- Ensure that the jumper connectors are mechanically secure.

Disconnect USB power before modifying the wiring.

## Known Mechanical Issue

During the full system integration test on 2026-12-14,
the red DHT22 power wire was accidentally disconnected.

This resulted in three measurement timeouts.

The sensor resumed normal operation after the power
connection was restored.

The Pico, display and Bluetooth LE receiver continued
operating without a system restart.

Improved connector retention and electrical insulation
are required before final enclosure assembly.

## Hardware Photographs

The prototype wiring and GPIO header modifications
are documented in the Physical Wiring Photographs
section below.

Additional photographs of the Grove sensor module
are available in [hardware.md](hardware.md).

Photographs of the final enclosed assembly remain
pending.

## References

- [Hardware documentation](hardware.md)
- [Raspberry Pi Pico documentation](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html)
- [Pimoroni MicroPython firmware](https://github.com/pimoroni/pimoroni-pico)
- [Grove DHT22 module](https://partco.fi/tuote/grove-temp-hum-sensor-pro-dht22-am2302-3748)
- [Grove jumper cable](https://partco.fi/tuote/grove-4-pin-fe-jumper-to-grove-4p-5pcs-3857)

- [Pimoroni Pico Display Pack 2.0 schematic (PIM580)](https://www.electrokit.com/upload/product/41018/41018848/pico_display_2_schematic.pdf)

## Physical Wiring Photographs

### Modified GPIO Headers

<img src="images/pico-gpio-modifications-top.jpg" width="450" alt="Modified GPIO headers viewed from the top">

<img src="images/pico-gpio-modifications-bottom.jpg" width="450" alt="Modified GPIO headers viewed from the bottom">

Physical implementation of the GPIO header modifications
used to connect the external DHT22 sensor while retaining
the display connection.

### Connected Prototype

<img src="images/pico-weather-display-assembly.jpg" width="600" alt="Complete Pico display and DHT22 wiring">

The connected prototype uses three Grove conductors:

| Wire colour | Function |
|---|---|
| Yellow | DHT22 data signal, GP2 |
| Red | Regulated 3.3 V supply |
| Black | Ground |
| White | Not connected |

The unused white conductor is secured within the
cable assembly.

The photographs show the initial prototype wiring.
Final connector retention, insulation and strain
relief remain pending.
