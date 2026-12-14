# Hardware

## Overview

The Raspberry Pi Pico Weather Display is designed as a compact,
standalone environmental monitoring device.

All sensor processing, Bluetooth LE reception and display rendering
are performed locally on the Raspberry Pi Pico 2 WH.

No external computer, server or network connection is required
during normal operation.

## Bill of Materials

| Component | Quantity | Status |
|---|---:|---|
| Raspberry Pi Pico 2 WH | 1 | Tested |
| Pimoroni Pico Display Pack 2.0 | 1 | Tested |
| Grove DHT22 / AM2302 sensor | 1 | Tested |
| Grove 4-pin female jumper cable | 1 | Tested |
| RuuviTag | 1 | Activation pending |
| Apple 5 W USB power adapter | 1 | Planned |
| USB-A to Micro-USB cable | 1 | Required |
| Additional conductive pin branch | 1 | Installed |
| Final enclosure | 1 | Pending |

## Raspberry Pi Pico 2 WH

| Specification | Value |
|---|---|
| Microcontroller | RP2350 |
| CPU | Dual-core Arm Cortex-M33 or Hazard3 RISC-V |
| Maximum CPU frequency | 150 MHz |
| SRAM | 520 KB |
| Flash memory | 4 MB |
| Wireless LAN | 2.4 GHz |
| Bluetooth | Bluetooth LE |
| GPIO logic voltage | 3.3 V |
| Programming interface | USB |

The WH version includes pre-installed GPIO headers.

Wireless LAN is not required by the current system architecture.

## Display

The Pimoroni Pico Display Pack 2.0 is connected directly to the
Raspberry Pi Pico GPIO headers.

| Specification | Value |
|---|---|
| Display technology | IPS LCD |
| Display size | 2.0 inches |
| Resolution | 320 x 240 pixels |
| Display controller | ST7789 |
| Interface | SPI |
| User buttons | 4 |
| RGB LED | 1 |
| Framebuffer format | RGB565 |
| Framebuffer size | 153,600 bytes |

The display was successfully tested with Pimoroni MicroPython
and the PicoGraphics library.

Initial testing used a backlight setting of 50 percent.

## Indoor Sensor

The indoor temperature and humidity sensor is a Grove DHT22
module based on the AM2302 sensor.

| Specification | Value |
|---|---|
| Temperature range | -40 to +80 C |
| Humidity range | 0 to 99.9 percent RH |
| Supply voltage used | 3.3 V |
| Communication | Single-wire digital interface |
| GPIO | GP2 |
| Physical GPIO pin | 4 |
| Minimum measurement interval | 2 seconds |
| Diagnostic measurement interval | 5 seconds |

The Grove sensor PCB contains surface-mounted components
identified as R1 and C1.

Their exact values and circuit connections have not been
independently verified.

No additional external resistor or capacitor was required
during initial functional testing.

## Outdoor Sensor

Outdoor measurements will be received from a dedicated RuuviTag
using Bluetooth LE advertisements.

The planned implementation supports Ruuvi RAWv2, also known
as Data Format 5.

Planned measurements include:

- Temperature.
- Relative humidity.
- Atmospheric pressure.
- Battery voltage.
- Received signal strength.

The dedicated RuuviTag has not yet been activated.

An existing RuuviTag installation used by another weather
dashboard is independent of this project and will remain
unchanged.

## GPIO Header Modifications

The display occupies the GPIO header connectors, requiring
physical modifications to provide access to the DHT22
connections.

The following modifications were implemented:

- Physical pin 3 (GND) bent sideways.
- Physical pin 4 (GP2) bent sideways.
- Physical pin 36 (3V3 OUT) retained in its original position.
- An additional conductive branch attached to physical pin 36.

These modifications allow the display and DHT22 to operate
simultaneously without a separate GPIO expansion board.

Both devices were successfully tested after the modifications.

See [wiring.md](wiring.md) for detailed connection information.

## Power Supply

The planned power supply is an existing Apple 5 W USB adapter.

| Specification | Value |
|---|---|
| Nominal output voltage | 5 V DC |
| Nominal output current | 1 A |
| Rated output power | 5 W |

The Pico supplies the DHT22 through its regulated 3.3 V output.

The RuuviTag uses its own battery.

Actual system current consumption has not yet been measured.
Final power supply validation remains pending.

## Memory Usage

Initial hardware tests produced the following MicroPython
heap measurements.

| Test configuration | Free heap memory |
|---|---:|
| Before display initialization | 426,624 bytes |
| After display initialization | 272,784 bytes |
| DHT22 and display integration, final | 270,976 bytes |
| Full system integration, initial | 269,744 bytes |
| Full system integration, minimum | 269,552 bytes |
| Full system integration, final | 269,680 bytes |

These figures represent available MicroPython heap memory,
not the total unused physical SRAM of the RP2350.

### Diagnostic Retest

The reusable diagnostic scripts produced the following
additional heap measurements.

| Test configuration | Free heap memory |
|---|---:|
| Firmware verification | 425,728 bytes |
| Display initialization and rendering, final | 271,920 bytes |
| Standalone DHT22, final | 424,000 bytes |
| Passive BLE scanning, final | 424,912 bytes |
| Ruuvi RAWv2 scanning, final | 424,160 bytes |
| DHT22 and display integration, final | 268,768 bytes |
| Full system integration, initial | 267,760 bytes |
| Full system integration, minimum | 267,632 bytes |
| Full system integration, final | 267,712 bytes |

The full integration retest completed all 60 DHT22
measurements successfully while receiving BLE and
Ruuvi RAWv2 advertisements.

Approximately 261 KiB of MicroPython heap remained
available after the test.

These measurements do not establish long-term memory
stability.

See [testing.md](testing.md) for detailed results.

## Mechanical Considerations

The final enclosure must provide:

- Secure GPIO and power connections.
- Electrical insulation around the modified header pins.
- Mechanical support for the display.
- Adequate ventilation around the DHT22 sensor.
- Access to the display buttons.
- Access to the USB power connector.
- Suitable separation between the DHT22 and heat-generating components.

During integration testing, the DHT22 power connector was
accidentally disconnected while adjusting the hardware.

The connection was restored and the sensor resumed normal
operation without restarting the Pico.

Improved mechanical retention is required before final
enclosure assembly.

## Hardware Photographs

The following photographs document the initial prototype
assembly and GPIO header modifications.

### Complete Prototype Assembly

<img src="images/pico-weather-display-assembly.jpg" width="600" alt="Pico weather display prototype with external DHT22 sensor">

The Raspberry Pi Pico 2 WH, Pimoroni Pico Display Pack 2.0
and Grove DHT22 sensor connected as a standalone prototype.

The unused white Grove conductor is secured separately.
The external sensor placement helps reduce the influence
of heat generated by the Pico and display.

### GPIO Header Modifications - Top View

<img src="images/pico-gpio-modifications-top.jpg" width="450" alt="Pico GPIO header modifications viewed from the top">

Modified GPIO headers providing access to the DHT22
signal, ground and regulated 3.3 V power supply.

### GPIO Header Modifications - Bottom View

<img src="images/pico-gpio-modifications-bottom.jpg" width="450" alt="Pico GPIO header modifications viewed from the bottom">

Bottom view of the modified GPIO headers and the
additional 3.3 V power connection.

### Grove DHT22 Sensor Module

<img src="images/grove-dht22-module.jpg" width="450" alt="Grove DHT22 sensor module and surface-mounted components">

The Grove DHT22 module includes surface-mounted
components identified on the PCB as R1 and C1.

Their exact component values have not been independently
verified.

### Prototype Status

These photographs document the initial functional
prototype, not the final mechanical assembly.

Connector retention, electrical insulation, cable
strain relief and enclosure design remain subject
to final mechanical validation.

Unnecessary image metadata was removed before
publication using ExifTool 13.68.

Original image resolution and orientation were retained.
All four JPEG files passed ExifTool validation.

## Component References

- Raspberry Pi Pico:
  https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html

- Pimoroni MicroPython:
  https://github.com/pimoroni/pimoroni-pico

- Pimoroni Pico Display Pack 2.0:
  https://partco.fi/tuote/pico-display-pack-2-0-11744

- Grove DHT22 / AM2302:
  https://partco.fi/tuote/grove-temp-hum-sensor-pro-dht22-am2302-3748

- Grove jumper cable:
  https://partco.fi/tuote/grove-4-pin-fe-jumper-to-grove-4p-5pcs-3857

- Ruuvi RAWv2 specification:
  https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2

- Pimoroni Pico Display Pack 2.0 schematic (PIM580):
  https://www.electrokit.com/upload/product/41018/41018848/pico_display_2_schematic.pdf

## Validation Status

Initial functional hardware validation was completed on
2026-12-14.

Long-term reliability, final power consumption and mechanical
assembly remain subject to further testing.
