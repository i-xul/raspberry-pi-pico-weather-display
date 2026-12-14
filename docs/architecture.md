# System Architecture

## Overview

The Raspberry Pi Pico Weather Display is a standalone
embedded environmental monitoring system.

All measurement processing, Bluetooth LE reception,
sensor state management and display rendering take
place locally on the Raspberry Pi Pico 2 WH.

The system does not require an external server, network
connection or external application during normal operation.

This document describes the software architecture,
including implemented components and planned application
functionality.
Individual hardware components have been validated, but
the complete production application is not yet implemented.

## Architectural Principles

- Standalone operation.
- Modular software components.
- Independent sensor operation.
- Separation of measurement acquisition and presentation.
- Automatic recovery from temporary sensor failures.
- Predictable memory consumption.
- Minimal external dependencies.
- Non-blocking operation where practical.
- Explicit measurement freshness tracking.
- Automatic startup after power restoration.
- Reproducible hardware diagnostics.
- Testable measurement decoding and validation.

## System Architecture

~~~mermaid
flowchart TD
    DHT["Grove DHT22"]
    RUUVI["RuuviTag"]
    DHT_DRIVER["DHT22 driver"]
    BLE["Bluetooth LE receiver"]
    DECODER["RAWv2 decoder"]
    VALIDATOR["Measurement validation"]
    STATE["Sensor state and freshness"]
    DISPLAY["Display renderer"]
    BUTTONS["Button input"]
    CONFIG["Local configuration"]
    MAIN["Application controller"]
    LCD["Pico Display Pack 2.0"]

    DHT --> DHT_DRIVER
    RUUVI -->|BLE advertisements| BLE
    BLE --> DECODER
    DHT_DRIVER --> VALIDATOR
    DECODER --> VALIDATOR
    VALIDATOR --> STATE
    STATE --> DISPLAY
    DISPLAY --> LCD
    BUTTONS --> MAIN
    CONFIG --> MAIN
    MAIN --> DHT_DRIVER
    MAIN --> BLE
    MAIN --> DISPLAY
~~~

## Application Source Code Structure

| File | Responsibility |
|---|---|
| src/main.py | Application entry point |
| src/app.py | Application controller and scheduling |
| src/config.py | Default configuration |
| src/config_local.py | Device-specific configuration |
| src/config_example.py | Public configuration example |
| src/dht22_sensor.py | Indoor sensor acquisition |
| src/ble_receiver.py | Bluetooth LE advertisement reception |
| src/ruuvi_decoder.py | RAWv2 payload decoding (implemented and validated) |
| src/validation.py | Measurement validation |
| src/sensor_state.py | Latest valid measurements and timestamps |
| src/freshness.py | Measurement freshness classification |
| src/display.py | Display rendering |
| src/buttons.py | Physical button handling |
| src/status_led.py | RGB LED status indication |

This structure is preliminary and may be refined during
implementation.

Hardware-independent modules should remain compatible
with desktop Python where practical to support automated
testing.

## Application Startup

~~~mermaid
flowchart TD
    POWER["USB power connected"]
    BOOT["MicroPython startup"]
    MAIN["Execute main.py"]
    CONFIG["Load configuration"]
    DISPLAY["Initialize display"]
    DHT["Initialize DHT22"]
    BLE["Initialize Bluetooth LE"]
    STATE["Initialize sensor states"]
    LOOP["Enter application loop"]

    POWER --> BOOT
    BOOT --> MAIN
    MAIN --> CONFIG
    CONFIG --> DISPLAY
    DISPLAY --> DHT
    DHT --> BLE
    BLE --> STATE
    STATE --> LOOP
~~~

Temporary sensor initialization failures should not
prevent unrelated components from operating.

The display should provide meaningful startup and
error information whenever display initialization
has succeeded.

## Application Scheduling

The initial implementation will use a cooperative
application loop.

Independent operations will be scheduled using
MicroPython monotonic timing functions:

- time.ticks_ms()
- time.ticks_diff()
- time.ticks_add()

Wall-clock time is not required for measurement
freshness monitoring.

Long blocking delays should be avoided in the main
application loop.

DHT22 measurements may temporarily block execution
while the sensor protocol is being processed.

Bluetooth LE reception will use the MicroPython
Bluetooth event interface.

The application must not assume that Bluetooth
callbacks and sensor operations are fully independent
at the hardware or firmware level.

Their interaction will be evaluated during integration
and long-term stability testing.

## Proposed Timing Configuration

| Operation | Initial interval |
|---|---|
| DHT22 measurement | 10 seconds |
| Bluetooth LE scanning | Continuous passive scanning |
| Bluetooth scan interval | 30 milliseconds |
| Bluetooth scan window | 30 milliseconds |
| Display refresh | 1 second |
| Freshness evaluation | 1 second |
| Button polling | 50 milliseconds |

These values are initial development defaults.

They are configurable and have not yet been optimized
for power consumption or production operation.

## DHT22 Acquisition

The DHT22 driver is responsible for:

- Initializing GPIO GP2.
- Performing scheduled measurements.
- Reading temperature and relative humidity.
- Handling communication timeouts.
- Returning measurement results to the application.
- Reporting acquisition failures.

The sensor must be allowed to stabilize after power-up.

Measurements must respect the minimum two-second
sampling interval.

A failed measurement must not overwrite the latest
valid measurement or refresh its timestamp.

Repeated failures must not stop Bluetooth reception
or display updates.

## Bluetooth LE Reception

The Bluetooth receiver is responsible for:

- Initializing the Bluetooth LE interface.
- Starting passive advertisement scanning.
- Receiving advertisement events.
- Extracting manufacturer-specific advertisement data.
- Identifying Ruuvi manufacturer data.
- Passing candidate RAWv2 payloads for decoding.

Relevant advertisement identifiers:

| Parameter | Value |
|---|---|
| Advertisement data type | 0xFF |
| Ruuvi manufacturer ID | 0x0499 |
| Manufacturer ID byte order | Little-endian |
| RAWv2 data format | 5 |
| RAWv2 payload length | 24 bytes |

Bluetooth event callbacks should remain short.

Advertisement data that must survive beyond the
callback must be copied before the callback returns.

Any intermediate packet storage must have a bounded
capacity to prevent uncontrolled memory growth.

Packet decoding and display rendering should take
place outside the Bluetooth callback.

## Ruuvi RAWv2 Decoder

The implemented RAWv2 decoder converts binary manufacturer
payloads into structured measurement values.

Supported fields include:

- Temperature.
- Relative humidity.
- Atmospheric pressure.
- Battery voltage.
- Transmit power.
- Acceleration on three axes.
- Movement counter.
- Measurement sequence number.
- Embedded MAC address.

Received signal strength is supplied separately by
the Bluetooth receiver.

The decoder must handle invalid or unavailable
measurement values according to the RAWv2 specification.

Malformed payloads must be rejected without interrupting
the application.

The decoder should remain independent of Bluetooth
hardware and display libraries.

## Sensor Identification

The production application will accept measurements
from the dedicated RuuviTag configured for this project.

Sensor identification will use the configured MAC
address and the identity information available in
the RAWv2 payload.

Advertisements from unrelated RuuviTags must not
update the configured outdoor sensor state.

Repeated measurement sequence numbers must not
artificially refresh measurement freshness.

Sequence counter wraparound and sensor restart
behavior must be considered during implementation.

The dedicated RuuviTag has not yet been activated.

## Measurement Validation

All decoded measurements must be validated before
updating the application sensor state.

Validation will include:

- Expected payload length.
- Supported data format.
- Configured sensor identity.
- Invalid RAWv2 sentinel values.
- Physical measurement ranges.
- Duplicate measurement detection where applicable.

Sensor-specific validation rules will be maintained
separately from display rendering.

An invalid measurement must not replace the most
recent valid measurement.

## Sensor State Management

Indoor and outdoor sensors will maintain independent
measurement states.

Each state should contain:

| Field | Purpose |
|---|---|
| Latest valid measurement | Most recent accepted sensor data |
| Last valid measurement time | Monotonic freshness timestamp |
| Last acquisition attempt | Diagnostic timing information |
| Last error | Most recent acquisition or validation error |
| Consecutive failures | Temporary failure tracking |
| Freshness status | Current measurement availability |

The outdoor sensor state will additionally contain
the measurement sequence number and received signal
strength.

A sensor failure must not invalidate measurements
from another sensor.

## Measurement Freshness

The following measurement states are planned:

| State | Meaning |
|---|---|
| NO DATA | No valid measurement received since startup |
| ONLINE | Valid measurement within the normal age limit |
| STALE | Last valid measurement is older than expected |
| ERROR | Last valid measurement exceeds the maximum age |

~~~mermaid
stateDiagram-v2
    [*] --> NO_DATA
    NO_DATA --> ONLINE: Valid measurement
    ONLINE --> STALE: Stale threshold exceeded
    STALE --> ERROR: Error threshold exceeded
    STALE --> ONLINE: New valid measurement
    ERROR --> ONLINE: New valid measurement
~~~

Freshness must be calculated from the last accepted
measurement, not the last communication attempt.

Invalid measurements and duplicate Ruuvi advertisements
must not refresh the measurement timestamp.

Indoor and outdoor freshness thresholds will be
configured independently.

The final threshold values will be selected after
observing normal sensor behavior.

## Display Architecture

The display renderer will use the Pimoroni PicoGraphics
library with an RGB565 framebuffer.

The initial display configuration is:

| Parameter | Value |
|---|---|
| Width | 320 pixels |
| Height | 240 pixels |
| Framebuffer format | RGB565 |
| Framebuffer size | 153,600 bytes |
| Initial backlight | 50 percent |

The renderer will consume validated sensor state
rather than communicate directly with sensors.

Planned display content includes:

- Indoor temperature.
- Indoor relative humidity.
- Outdoor temperature.
- Outdoor relative humidity.
- Atmospheric pressure.
- Outdoor sensor battery voltage.
- Bluetooth signal strength.
- Independent sensor freshness indicators.

Unavailable measurements must be clearly distinguishable
from valid measurements.

Stale measurements may remain visible with an explicit
stale indicator.

Measurements classified as ERROR must not be presented
as current valid readings.

The final visual layout will be designed separately.

## User Input

The Pico Display Pack 2.0 provides four physical buttons.

Planned button functions include:

- Display view navigation.
- Brightness adjustment.
- Sensor detail views.
- Diagnostic information.

Final button assignments have not yet been selected.

Button handling should include debounce logic and
must not block normal measurement acquisition.

## RGB Status LED

The onboard RGB LED may provide additional system
status information.

Possible uses include:

- Startup indication.
- Normal operation.
- Temporary sensor failure.
- Persistent sensor error.

Final LED colors and behavior remain undecided.

The LED should not be required for interpreting
measurement availability.

## Error Handling and Recovery

~~~mermaid
flowchart TD
    READ["Acquire measurement"]
    VALID{"Measurement valid?"}
    ACCEPT["Update measurement and timestamp"]
    REJECT["Record error"]
    KEEP["Retain previous valid measurement"]
    FRESH["Evaluate freshness"]
    RENDER["Update display"]
    NEXT["Continue application loop"]

    READ --> VALID
    VALID -->|Yes| ACCEPT
    VALID -->|No| REJECT
    REJECT --> KEEP
    ACCEPT --> FRESH
    KEEP --> FRESH
    FRESH --> RENDER
    RENDER --> NEXT
    NEXT --> READ
~~~

Recoverable sensor errors should be handled locally.

Unexpected programming errors must remain visible
during development and must not be silently ignored.

Automatic Bluetooth reinitialization and hardware
watchdog recovery may be introduced after the basic
application has been validated.

A watchdog must not conceal recurring software
failures or cause unnecessary restart loops.

## Memory Management

The production application must operate within the
available MicroPython heap.

Initial integration testing demonstrated a minimum
free heap of 269,552 bytes with the display, DHT22
and Bluetooth LE receiver active.

Memory management principles:

- Allocate the display framebuffer once.
- Avoid unbounded packet queues.
- Avoid unlimited measurement history.
- Minimize unnecessary temporary objects.
- Avoid repeated initialization of hardware drivers.
- Monitor heap usage during diagnostic testing.
- Evaluate garbage collection behavior during
  long-term operation.

The initial test results do not establish the final
application memory footprint or long-term stability.

## Configuration Management

Default configuration will be maintained in config.py.

Device-specific settings will be maintained in
config_local.py.

The local configuration file is excluded from Git
version control.

A public config_example.py file will document the
supported configuration options.

Planned configuration parameters include:

- DHT22 GPIO.
- DHT22 measurement interval.
- Dedicated RuuviTag MAC address.
- Bluetooth scanning parameters.
- Sensor freshness thresholds.
- Display refresh interval.
- Display brightness.
- Diagnostic verbosity.

Actual device identifiers must not be included in
public source code or diagnostic output committed
to the repository.

## Data Storage

The initial application will retain the latest valid
measurements in memory.

Persistent measurement history is not required for
the first production version.

Routine sensor measurements will not be written
continuously to the internal flash filesystem.

This avoids unnecessary flash wear and keeps the
initial application simple.

Historical graphs and persistent storage may be
evaluated as future enhancements.

## Network Independence

The initial production application will not require:

- Wi-Fi connectivity.
- Internet connectivity.
- MQTT.
- HTTP APIs.
- NTP synchronization.
- External databases.
- External application servers.
- Venus OS integration.

The existing Raspberry Pi Zero weather dashboard
will remain operationally independent.

Any future network integration must be optional
and must not compromise standalone operation.

## Related Project and Code Reuse

The following existing project provides relevant
experience and implementation concepts:

https://github.com/i-xul/raspberry-pi-zero-weather-dashboard

Potentially reusable components include:

- Ruuvi RAWv2 decoding.
- Measurement validation.
- Sensor identity filtering.
- Duplicate measurement detection.
- Measurement freshness classification.

Linux-specific dependencies, Bleak, BlueZ and HTTP
API components will not be transferred directly to
the Pico implementation.

MicroPython compatibility must be verified.

The existing repository did not report a recognized
license during the initial license check.

Code ownership and applicable third-party license
requirements must be reviewed before transferring
source code.

The existing project will not be modified as part
of this implementation.

## Testing Architecture

Hardware-independent modules will be tested using
desktop Python where practical.

Hardware-specific behavior will be validated using
reusable MicroPython diagnostic scripts.

| Directory | Purpose |
|---|---|
| tests/ | Automated software tests |
| diagnostics/ | Physical hardware validation |
| src/ | Production application |
| tools/ | Development and deployment utilities |

Planned automated tests include:

- Valid RAWv2 payload decoding.
- Invalid payload lengths.
- Unsupported data formats.
- Invalid measurement sentinel values.
- Measurement range validation.
- Sensor identity filtering.
- Duplicate sequence detection.
- Sequence counter wraparound.
- Freshness state transitions.
- Monotonic timer wraparound handling.

Hardware integration and long-term operation must
be tested on the physical Pico.

## Implementation Roadmap

| Stage | Implementation |
|---|---|
| 1 | Preserve hardware diagnostics |
| 2 | Implement RAWv2 decoder and automated tests (completed) |
| 3 | Implement measurement validation |
| 4 | Activate dedicated RuuviTag |
| 5 | Implement Bluetooth receiver and filtering |
| 6 | Implement DHT22 acquisition |
| 7 | Implement independent sensor states |
| 8 | Implement freshness monitoring |
| 9 | Implement application controller |
| 10 | Implement display rendering |
| 11 | Implement button and LED handling |
| 12 | Validate persistent application deployment |
| 13 | Perform integration and recovery testing |
| 14 | Perform long-term stability testing |
| 15 | Validate final power supply and mechanical assembly |

The implementation order may be adjusted based on
hardware test results and software dependencies.

## Related Documentation

- [Hardware](hardware.md)
- [Wiring and GPIO connections](wiring.md)
- [Installation and development environment](installation.md)
- [Hardware validation and testing](testing.md)

## Implemented RAWv2 Decoder

### Implementation Status

The hardware-independent RAWv2 decoder is implemented
and functionally validated.

| Component | Status |
|---|---|
| RAWv2 binary payload decoder | Implemented and validated |
| Desktop Python unit tests | Implemented and passed |
| MicroPython decoder diagnostic | Implemented and passed |
| Live BLE receiver integration | Pending |
| Sensor-specific MAC filtering | Pending |
| Physical measurement validation | Pending |
| Measurement sequence handling | Pending |
| Sensor freshness monitoring | Pending |

### Module Interface

Source file:

[src/ruuvi_decoder.py](../src/ruuvi_decoder.py)

Public decoder function:

~~~python
decode_rawv2(payload)
~~~

The function accepts a bytes object containing the
24-byte Ruuvi Data Format 5 payload.

The Bluetooth manufacturer identifier is not part
of the decoder input.

The decoder exposes the following protocol constants:

| Constant | Value |
|---|---:|
| MANUFACTURER_ID | 0x0499 |
| DATA_FORMAT | 5 |
| PAYLOAD_LENGTH | 24 |

### Binary Payload Structure

| Byte offset | Length | Field |
|---|---:|---|
| 0 | 1 | Data format |
| 1-2 | 2 | Temperature |
| 3-4 | 2 | Relative humidity |
| 5-6 | 2 | Atmospheric pressure |
| 7-8 | 2 | X-axis acceleration |
| 9-10 | 2 | Y-axis acceleration |
| 11-12 | 2 | Z-axis acceleration |
| 13-14 | 2 | Battery voltage and transmit power |
| 15 | 1 | Movement counter |
| 16-17 | 2 | Measurement sequence number |
| 18-23 | 6 | Embedded MAC address |

The numeric fields are unpacked using the big-endian
struct format:

~~~python
struct.unpack_from(">hHHhhhHBH", payload, 1)
~~~

### Decoded Data Contract

The decoder returns a dictionary containing 12 fields.

| Field | Type | Unit or representation |
|---|---|---|
| data_format | int | RAWv2 format identifier |
| temperature | float or None | Degrees Celsius |
| humidity | float or None | Percent relative humidity |
| pressure | float or None | hPa |
| acceleration_x_mg | int or None | mg |
| acceleration_y_mg | int or None | mg |
| acceleration_z_mg | int or None | mg |
| battery_voltage_mv | int or None | mV |
| tx_power_dbm | int or None | dBm |
| movement_counter | int or None | Counter |
| measurement_sequence | int or None | Sequence number |
| mac_address | str or None | Uppercase colon-separated hexadecimal |

Protocol-defined unavailable measurement values
are represented by None.

The data format field remains an integer.

### Error Handling

| Condition | Decoder behavior |
|---|---|
| Input is not a bytes object | Raises TypeError |
| Payload length is not 24 bytes | Raises ValueError |
| Data format is not 5 | Raises ValueError |
| Protocol-defined unavailable value | Returns None for the affected field |
| Representable but physically invalid measurement | Decodes the protocol value |

Physical measurement validation is intentionally
outside the decoder's responsibility.

### Module Responsibilities

The decoder is responsible for:

- Payload type and length validation.
- RAWv2 data format validation.
- Binary field extraction.
- Signed and unsigned integer interpretation.
- Protocol-defined unit conversions.
- Unavailable-value handling.
- Embedded MAC address formatting.

The decoder is not responsible for:

- Bluetooth scanning or advertisement parsing.
- Manufacturer identifier filtering.
- Configured sensor MAC address filtering.
- Physical measurement range validation.
- Duplicate sequence number handling.
- Sensor freshness monitoring.
- Display rendering.
- Network communication.
- Persistent storage.

### Planned Application Integration

~~~mermaid
flowchart TD
    A["BLE advertisement"] --> B["BLE receiver"]
    B --> C["Manufacturer and payload filtering"]
    C --> D["RAWv2 decoder - implemented"]
    D --> E["Sensor identity verification"]
    E --> F["Physical measurement validation"]
    F --> G["Sequence and freshness handling"]
    G --> H["Sensor state"]
    H --> I["Display rendering"]
~~~

The diagram represents the planned production data
flow. Only the independent RAWv2 decoder has been
implemented and validated as an application module.

The earlier hardware diagnostics established BLE
advertisement detection and display operation
independently of this application architecture.

Decoding is intended to occur outside the BLE IRQ
callback. The receiver must retain a safe copy of
the required advertisement data before processing.

The decoder itself does not maintain persistent
sensor state.

### Source Reuse and MicroPython Compatibility

The decoder and original desktop unit tests were
adapted from:

https://github.com/i-xul/raspberry-pi-zero-weather-dashboard

The original project owner authorized reuse under
the MIT license for this implementation.

Original source paths and Git blob identifiers
are recorded in the adapted Python files.

MicroPython compatibility changes:

- Removed the desktop typing dependency.
- Removed decoder function type annotations.
- Replaced the keyword offset argument of
  struct.unpack_from with a positional argument.

The original decoding formulas, returned fields
and unavailable-value handling were retained.

The decoder requires only the struct module and
standard Python language functionality.

Protocol specification:

https://docs.ruuvi.com/communication/bluetooth-advertisements/data-format-5-rawv2

### Recorded Validation Results

| Parameter | Result |
|---|---:|
| Desktop Python unit tests | 15/15 passed |
| MicroPython functional tests | 15/15 passed |
| Repeated MicroPython decodes | 1000/1000 |
| Repeated decoding test duration | 1678 ms |
| Observed decoder import heap reduction | 1760 bytes |
| Initial free heap during repeated decoding | 412464 bytes |
| Minimum sampled free heap | 412464 bytes |
| Final free heap | 412464 bytes |
| Maximum sampled heap reduction | 0 bytes |

The recorded execution time includes test assertions,
garbage collection and diagnostic output.

The import heap observation was recorded in the
temporary mount-based diagnostic environment.

The repeated decoding test demonstrated unchanged
post-collection heap checkpoints during the test.

These observations do not establish peak allocation
requirements, production runtime performance or
long-term memory leak absence.

Detailed test results and reproducible commands
are documented in:

- [Hardware and Software Validation](testing.md)
- [MicroPython Decoder Diagnostic](../diagnostics/ruuvi_decoder_test.py)
- [Desktop Unit Tests](../tests/test_ruuvi_decoder.py)

### Remaining Integration Work

The next implementation stages will establish live
RAWv2 payload reception, dedicated sensor identity
verification and measurement validation.

The decoder will remain independent of Bluetooth,
display, sensor state and freshness implementations.
