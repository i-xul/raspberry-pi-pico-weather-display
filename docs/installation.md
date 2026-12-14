# Installation and Development Environment

## Overview

This document describes the development environment, firmware
installation and USB programming workflow used by the
Raspberry Pi Pico Weather Display project.

The final application installation procedure will be added
once the production software is available.

## Development Environment

The primary development platform is Windows 11.

| Tool | Validated version |
|---|---|
| Windows | Windows 11 |
| PowerShell | 7.7.1 |
| Python | 3.13.16 |
| pip | 26.2.1 |
| mpremote | 1.29.0 |
| pyserial | 3.5 |
| Git | 2.56.0.windows.2 |
| GitHub CLI | 2.106.1 |
| Code editor | VSCodium |

These versions describe the environment used during initial
development on 2026-12-14.

They are not strict minimum version requirements.

## Repository

The public source code repository is available at:

https://github.com/i-xul/raspberry-pi-pico-weather-display

The project is licensed under the MIT License.

### Clone the Repository

```powershell
git clone https://github.com/i-xul/raspberry-pi-pico-weather-display.git
Set-Location raspberry-pi-pico-weather-display
```

The primary development workspace is:

```text
F:\GITHUB_PROJEKTIT\raspberry-pi-pico-weather-display
```

Open the repository in VSCodium:

```powershell
codium .
```

## Python Development Tools

Verify that Python and pip are available:

```powershell
python --version
python -m pip --version
```

Install mpremote:

```powershell
python -m pip install mpremote
```

Verify the installation:

```powershell
python -m pip show mpremote
python -m mpremote --help
```

The mpremote utility provides USB serial communication,
interactive execution and filesystem access for MicroPython
devices.

## MicroPython Firmware

This project uses the Pimoroni MicroPython firmware rather
than the standard Raspberry Pi MicroPython distribution.

The Pimoroni firmware provides the PicoGraphics library
required by the Pico Display Pack 2.0.

Firmware releases are available at:

https://github.com/pimoroni/pimoroni-pico/releases

Select the firmware intended for the Raspberry Pi Pico 2 W.

The firmware must provide the following Python modules:

- bluetooth
- picographics
- dht
- machine
- gc
- time

## Firmware Installation

1. Disconnect USB power from the Pico.
2. Press and hold the BOOTSEL button.
3. Connect the Pico to the development computer using USB.
4. Release the BOOTSEL button after the USB storage device appears.
5. Copy the compatible Pimoroni UF2 firmware file to the device.
6. Wait for the Pico to reboot automatically.
7. Verify that a USB serial device appears in Windows.

Installing firmware is a separate operation from uploading
MicroPython application files.

Back up any existing application files before replacing
firmware on an already configured device.

## Validated Firmware

The firmware used during initial hardware validation
reported the following version information:

```text
Pimoroni firmware: 3.4.0
MicroPython: v1.29.0-2
Board: pico2_w
Platform: rp2
Microcontroller: RP2350
Firmware build date: 2026-08-31
Compiler: GNU 13.3.1
```

The exact downloaded UF2 filename and firmware checksum
were not recorded during initial installation.

## USB Serial Connection

List the available Windows serial ports:

```powershell
Get-CimInstance Win32_SerialPort |
    Select-Object DeviceID, Name, Description
```

List devices detected by mpremote:

```powershell
python -m mpremote connect list
```

The development Pico was detected on COM3 during initial
testing.

The assigned COM port may differ between computers,
USB ports and individual Pico devices.

Replace COM3 in the following examples if necessary.

## Firmware Verification

```powershell
python -m mpremote connect COM3 exec "import sys, os, gc; gc.collect(); print(sys.version); print(sys.platform); print(os.uname()); print('Free RAM:', gc.mem_free())"
```

The initial firmware verification reported approximately
426,880 bytes of free MicroPython heap memory.

## Required Module Verification

```powershell
python -m mpremote connect COM3 exec "import bluetooth, picographics, dht, machine, gc, time; print('Required modules: OK')"
```

All required modules were successfully imported during
initial development.

## Interactive MicroPython REPL

Connect to the MicroPython REPL:

```powershell
python -m mpremote connect COM3 repl
```

Use Ctrl-X to exit the mpremote REPL.

## Executing Diagnostic Code

Temporary diagnostic programs can be executed directly
from the development computer.

```powershell
python -m mpremote connect COM3 exec "print('Pico connection OK')"
```

A multiline PowerShell here-string can also be used:

```powershell
$code = @"
import gc

gc.collect()
print("Free RAM:", gc.mem_free())
"@

python -m mpremote connect COM3 exec $code
```

This method executes Python code without installing it
as a persistent application on the Pico filesystem.

Reusable hardware diagnostic programs will be maintained
in the diagnostics directory.

## Running Local Python Files

MicroPython scripts can be executed from local files:

```powershell
python -m mpremote connect COM3 run diagnostics/example.py
```

The example filename is illustrative and does not refer
to an existing diagnostic script.

## Pico Filesystem

List the files currently stored on the Pico:

```powershell
python -m mpremote connect COM3 fs ls
```

The initial firmware installation reported an empty
MicroPython filesystem.

Hardware validation was performed using temporary code
execution rather than persistent application installation.

## Persistent Application Deployment

The production application will be maintained in src/.

The planned entry point is main.py.

MicroPython executes main.py automatically during normal
device startup when the file is present on the device.

The final deployment procedure will include:

- Application file transfer.
- Device-specific configuration.
- Verification of installed files.
- Automatic startup testing.
- Recovery and troubleshooting instructions.

Persistent application deployment has not yet been
implemented or validated.

## GitHub CLI

GitHub CLI is optional for running the weather display.

It is used for repository management during development.

Install GitHub CLI on Windows:

```powershell
winget install --id GitHub.cli --exact --source winget
```

Verify installation and authenticate:

```powershell
gh --version
gh auth login
gh auth status
```

The development environment uses HTTPS for Git operations.

GitHub authentication credentials must not be stored in
the project repository.

## Device-Specific Configuration

The dedicated RuuviTag will be identified using its
Bluetooth MAC address.

Actual device identifiers and local configuration values
must not be committed to the public repository.

A public example configuration and a separate ignored
local configuration file are planned.

## Troubleshooting

### USB Serial Device Not Detected

- Verify that the USB cable supports data transfer.
- Check the Windows Device Manager.
- Try another USB port.
- Verify that the Pico is not in BOOTSEL mode.
- Reconnect the device and repeat serial port detection.

### Serial Port Access Denied

- Close other serial terminals.
- Close existing mpremote sessions.
- Verify the selected COM port.
- Reconnect the Pico if necessary.

### PicoGraphics Import Failure

- Verify that the installed firmware is the Pimoroni build.
- Verify that the firmware targets the Pico 2 W.
- Repeat the required module verification.

### Display Not Working

- Disconnect USB power before inspecting the hardware.
- Verify display alignment and header connections.
- Check the modified GPIO headers.
- Verify the display initialization code.

### DHT22 Measurement Timeout

- Verify the 3.3 V power connection.
- Verify the ground connection.
- Verify the GP2 data connection.
- Allow the sensor to stabilize after power-up.
- Respect the minimum two-second measurement interval.

A temporary DHT22 power disconnection caused three
ETIMEDOUT errors during integration testing.

The sensor recovered automatically after the connection
was restored.

## Runtime Dependencies

The finished device is intended to operate independently
of the development computer.

Normal operation will not require:

- Windows.
- Python installed on an external computer.
- mpremote.
- Git or GitHub.
- Wi-Fi.
- Internet access.
- External APIs.
- MQTT brokers.
- Venus OS modifications.

The Pico will execute its installed MicroPython application
locally using USB power.

## References

- [Hardware documentation](hardware.md)
- [Wiring documentation](wiring.md)
- [Pimoroni MicroPython](https://github.com/pimoroni/pimoroni-pico)
- [MicroPython documentation](https://docs.micropython.org/)
- [mpremote documentation](https://docs.micropython.org/en/latest/reference/mpremote.html)
- [GitHub CLI](https://cli.github.com/)
