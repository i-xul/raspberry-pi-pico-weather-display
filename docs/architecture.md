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
Individual hardware components, the independent RAWv2
decoder and the production Bluetooth LE receiver have
been implemented or validated as appropriate.

On 2026-12-16, production receiver implementation and
component-level validation were completed, including
bounded packet buffering, target sensor filtering,
duplicate handling and Bluetooth lifecycle management.

On 2026-12-15, preliminary live RuuviTag reception,
RAWv2 decoding, sensor identity filtering and duplicate
sequence detection were successfully validated.

The complete production application is not yet implemented.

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
- Display inactivity power saving without interrupting sensor acquisition.

## System Architecture

~~~mermaid
flowchart TD
    DHT["Grove DHT22"]
    RUUVI["RuuviTag"]
    DHT_DRIVER["DHT22 driver"]
    BLE["BLE receiver - implemented"]
    DECODER["RAWv2 decoder - implemented"]
    VALIDATOR["Measurement validation"]
    STATE["Sensor state and freshness"]
    DISPLAY["Display renderer"]
    BUTTONS["Button input"]
    POWER_SAVE["Display inactivity control"]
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
    BUTTONS --> POWER_SAVE
    MAIN --> POWER_SAVE
    POWER_SAVE --> DISPLAY
    CONFIG --> MAIN
    CONFIG --> BLE
    MAIN --> DHT_DRIVER
    MAIN --> BLE
    MAIN --> DISPLAY
~~~

## Application Source Code Structure

| File | Responsibility |
|---|---|
| src/main.py | Application entry point |
| src/app.py | Application controller and scheduling |
| src/config.py | Default BLE configuration and MAC validation (implemented) |
| src/config_local.py | Private target sensor configuration (local only) |
| src/config_example.py | Public configuration template (implemented) |
| src/dht22_sensor.py | Indoor sensor acquisition |
| src/ble_receiver.py | Bluetooth LE reception, filtering and buffering (implemented and validated) |
| src/ruuvi_decoder.py | RAWv2 payload decoding (implemented and validated) |
| src/validation.py | Measurement validation |
| src/sensor_state.py | Latest valid measurements and timestamps |
| src/freshness.py | Measurement freshness classification |
| src/display.py | Display rendering and backlight control |
| src/buttons.py | Physical button handling and wake-up events |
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

The implemented Bluetooth receiver uses the MicroPython
Bluetooth event interface.

The application will call poll() regularly to process
queued packets outside the Bluetooth callback.

The initial polling interval is 50 milliseconds.

The application may need to process additional queued
packets after temporarily blocking sensor operations.
The final scheduling policy will be selected during
application integration.

The application must not assume that Bluetooth
callbacks and sensor operations are fully independent
at the hardware or firmware level.

Their interaction will be evaluated during integration
and long-term stability testing.

Display inactivity control must operate independently
of sensor acquisition and freshness evaluation.

The application must continue processing BLE events,
DHT22 measurements and button input while the display
backlight is disabled.

The inactivity timer will use monotonic timing functions
rather than blocking delays or wall-clock time.

## Proposed Timing Configuration

| Operation | Initial interval |
|---|---|
| DHT22 measurement | 10 seconds |
| Bluetooth LE scanning | Continuous passive scanning |
| Bluetooth scan interval | 30 milliseconds |
| Bluetooth scan window | 30 milliseconds |
| BLE receiver polling | 50 milliseconds |
| Display refresh | 1 second while visible |
| Freshness evaluation | 1 second |
| Button polling | 50 milliseconds |
| Display inactivity timeout | 300 seconds |

The acquisition and scheduling intervals are initial
development defaults.

The five-minute display inactivity timeout is an explicit
functional requirement.

The timing configuration has not yet been optimized or
validated for complete production operation.

## DHT22 Acquisition

The production acquisition module is implemented in
[`src/dht22_sensor.py`](../src/dht22_sensor.py).

Its responsibility is to obtain scheduled indoor
temperature and humidity measurements while keeping
measurement acquisition separate from application-level
validation, sensor state and display rendering.

### Hardware and Configuration

| Parameter | Configuration constant | Value |
| --- | --- | --- |
| Data GPIO | `DHT22_PIN` | 2 |
| Default interval | `DHT22_MEASUREMENT_INTERVAL_MS` | 10000 ms |
| Minimum interval | `DHT22_MIN_INTERVAL_MS` | 2000 ms |
| Maximum interval | `DHT22_MAX_INTERVAL_MS` | 3600000 ms |

The default sensor is constructed using the native
MicroPython `dht.DHT22(machine.Pin(pin))` interface.

The Grove module is supplied from the Pico 3.3 V rail.
The sensor module includes a data pull-up and local
decoupling components.

### Public Interface

```python
from dht22_sensor import DHT22Sensor

sensor = DHT22Sensor()
measurement = sensor.poll()
statistics = sensor.get_stats()
```

The constructor accepts optional `pin`, `interval_ms`,
`sensor`, `clock` and `ticks_diff` arguments.

Injected dependencies allow deterministic desktop
testing without importing physical hardware drivers.

The constructor validates configuration and the sensor
interface. It does not initiate a measurement.

### Measurement Scheduling

The initial measurement is permitted two seconds after
construction, independently of the configured recurring
measurement interval.

Subsequent attempts are scheduled from the actual start
time of the previous attempt, including failed attempts.

The scheduler uses `time.ticks_ms()` and
`time.ticks_diff()` by default. It does not compare
absolute tick values directly.

The configured one-hour maximum interval is comfortably
below the positive tick difference limit observed on
the target firmware.

The application must continue polling regularly. Tick
difference arithmetic is not intended to reconstruct
arbitrarily long periods during which polling is suspended.

```mermaid
flowchart TD
    A["Poll DHT22 sensor"] --> B{"Measurement due?"}
    B -->|No| C["Return None"]
    B -->|Yes| D["Record attempt start"]
    D --> E["Measure and read sensor"]
    E --> F{"Acquisition outcome"}
    F -->|Success| G["Record completion timestamp"]
    G --> H["Return new measurement"]
    F -->|Expected communication error| I["Update error counters"]
    I --> C
    F -->|Unexpected exception| J["Propagate exception"]
```

There are no catch-up measurements and no immediate
retries following communication failures.

Polling does not sleep while waiting for the next
measurement. The underlying hardware acquisition is
synchronous.

### Measurement Data Contract

A successful measurement returns a new dictionary:

```python
{
    "temperature": 23.5,
    "humidity": 42.0,
    "received_ms": 2025,
}
```

The values above are illustrative, not a recorded
physical measurement.

| Field | Meaning |
| --- | --- |
| `temperature` | Raw sensor temperature in degrees Celsius |
| `humidity` | Raw relative humidity in percent |
| `received_ms` | Monotonic tick timestamp after acquisition |

`None` indicates either that a measurement is not due
or that an expected communication failure occurred.

Identical temperature and humidity values from separate
successful acquisitions remain distinct measurements.

The module does not reject physically implausible
values, maintain the last accepted application
measurement or determine freshness. Those responsibilities
belong to subsequent application modules.

### Communication Error Handling

Expected recoverable errors include:

- `OSError` and its subclasses.
- An exact plain `Exception` with arguments equal to
  `("checksum error",)`.

The second exception form was verified using the native
DHT driver on the target MicroPython firmware with an
injected buffer reader.

Other exception types, checksum-like messages with
different arguments, and unexpected runtime failures
are propagated unchanged.

`KeyboardInterrupt` and `SystemExit` are not suppressed.

A failed communication attempt preserves the previous
successful measurement timestamp. The next attempt
remains subject to the configured interval.

### Diagnostic Statistics

| Counter or timestamp | Meaning |
| --- | --- |
| `measurement_attempts` | Number of started attempts |
| `successful_measurements` | Number of successful acquisitions |
| `measurement_errors` | Expected communication failures |
| `consecutive_errors` | Expected failures since the last success |
| `last_attempt_ms` | Most recent attempt start, or None |
| `last_success_ms` | Most recent successful completion, or None |

Statistics are returned as independent dictionary
snapshots.

An unexpected propagated exception increments the
attempt counter but does not increment the expected
communication error counter.

Consequently, attempt accounting is expected to balance
between successes and communication errors during
normal acquisition, but not necessarily after an
unexpected exception has propagated.

### Combined Sensor Scheduling

The production BLE receiver and DHT22 module were
validated together using a cooperative polling loop.

The loop period is not a hard real-time guarantee:
synchronous DHT22 acquisition temporarily delays
application execution.

Successful physical DHT22 acquisitions occupied
approximately 271 to 274 ms during combined testing.

The BLE receiver retained its bounded 16-packet queue.
The maximum observed queue high watermark was two
packets, with zero overflows.

No queue capacity increase was required.

### Production DHT22 Validation Status

| Validation | Result |
| --- | --- |
| Permanent DHT22 unit tests | 60/60 PASS |
| Complete desktop regression | 174/174 PASS |
| Standalone physical measurements | 40/40 PASS |
| Combined physical test phases | 6/6 PASS |
| Combined DHT22 measurements | 257/257 PASS |
| Combined new RuuviTag measurements | 809 |
| Continuous combined endurance | 30 minutes |

The production acquisition modules are ready for
measurement validation and sensor state integration.

Complete display integration, long-term standalone
operation and calibrated accuracy validation remain
outside the completed acquisition validation scope.

## Bluetooth LE Reception

The production Bluetooth LE receiver is implemented in
[src/ble_receiver.py](../src/ble_receiver.py).

It receives continuous passive advertisements from one
configured RuuviTag and provides decoded measurements
to the application through a polling interface.

The receiver is responsible for:

- Bluetooth interface activation and shutdown.
- Advertisement structure validation.
- Ruuvi manufacturer and RAWv2 format identification.
- Target sensor identity filtering.
- Bounded FIFO packet buffering.
- Packet ownership transfer.
- RAWv2 decoding outside the Bluetooth callback.
- Consecutive duplicate measurement detection.
- Reception metadata and diagnostic counters.

Relevant advertisement identifiers:

| Parameter | Value |
|---|---|
| Advertisement data type | 0xFF |
| Ruuvi manufacturer ID | 0x0499 |
| Manufacturer ID byte order | Little-endian |
| RAWv2 data format | 5 |
| RAWv2 payload length | 24 bytes |

The Bluetooth callback classifies incoming advertisements
and copies accepted payloads into preallocated storage.

Decoding and application-level measurement processing
take place outside the callback.

The receiver does not initialize the display, acquire
DHT22 measurements or maintain application freshness
states.

### Preliminary Live Reception Validation

Temporary development scripts successfully demonstrated
targeted BLE reception and live RAWv2 decoding on
2026-12-15.

The tests included one 30-second targeted scan and
two separate 60-second live decoding runs.

| Parameter | Recorded result |
|---|---:|
| Target advertisements across all three tests | 140 |
| Other Ruuvi advertisements excluded | 96 |
| Target packets decoded during the live decoding tests | 117 |
| New measurements within the respective live tests | 46 |
| Duplicate measurements during live decoding | 71 |
| Reported decoding errors | 0 |
| Reported target address mismatches | 0 |
| Observed packet buffer overwrites | 0 |

The dedicated sensor was located indoors near the Pico.
Outdoor reception range has not yet been validated.

Detailed results are available in
[Live RuuviTag Validation](testing.md#live-ruuvitag-validation).

### Production Receiver Implementation

The production receiver implements the buffering,
filtering and lifecycle requirements identified during
preliminary live reception validation.

The temporary development scripts used single pending
packet storage. Their absence of reported overwrites
did not establish safe ownership transfer under every
possible callback interleaving.

The production implementation replaces that approach
with a bounded single-producer, single-consumer queue.

### Receiver Data Flow

~~~mermaid
flowchart TD
    ADV["BLE advertisement"]
    IRQ["Bluetooth IRQ callback"]
    CLASSIFY["Validate and classify advertisement"]
    TARGET{"Accepted target packet?"}
    SPACE{"Queue space available?"}
    COPY["Copy payload and reception metadata"]
    QUEUE["Bounded FIFO queue"]
    DROP["Count overflow and reject incoming packet"]
    POLL["Application calls poll()"]
    DECODE["RAWv2 decoder"]
    SEQUENCE{"New available sequence?"}
    RESULT["Return measurement and reception metadata"]
    IGNORE["Count and reject packet"]
    VALIDATE["Production measurement validation"]
    STATE["Planned sensor state and freshness"]

    ADV --> IRQ
    IRQ --> CLASSIFY
    CLASSIFY --> TARGET
    TARGET -->|No| IGNORE
    TARGET -->|Yes| SPACE
    SPACE -->|Yes| COPY
    SPACE -->|No| DROP
    COPY --> QUEUE
    QUEUE --> POLL
    POLL --> DECODE
    DECODE -->|Valid payload| SEQUENCE
    DECODE -->|Decode error| IGNORE
    SEQUENCE -->|No| IGNORE
    SEQUENCE -->|Yes| RESULT
    RESULT --> VALIDATE
    VALIDATE --> STATE
~~~

Advertisement classification and queue insertion take
place in the Bluetooth callback.

Queue removal, decoding and sequence handling take
place in the application context.

Measurement validation and sensor state management
remain separate planned application modules.

### Advertisement Classification

The classifier validates advertisement data structures
before accessing manufacturer-specific payload fields.

The implemented classification categories are:

| Classification | Meaning |
|---|---|
| PACKET_IGNORED | No supported Ruuvi RAWv2 payload |
| PACKET_MALFORMED | Invalid advertisement structure or RAWv2 field |
| PACKET_OTHER_RUUVI | Consistent non-target Ruuvi identity |
| PACKET_ADDRESS_MISMATCH | Inconsistent advertisement and embedded identity |
| PACKET_TARGET | Valid RAWv2 payload matching the configured target |

The classifier verifies:

- Advertisement field boundaries.
- Manufacturer identifier.
- RAWv2 data format.
- Exact RAWv2 payload length.
- Bluetooth address length.
- Embedded RAWv2 MAC address.
- Consistency between advertisement and embedded addresses.
- Duplicate RAWv2 manufacturer fields.
- Advertisement termination and padding.

Accepted target packets must match the configured MAC
address in both identity fields.

The classifier returns a classification and a payload
offset. The offset is usable only for accepted target
packets.

The advertisement memoryview must not be retained after
the Bluetooth callback returns.

### Bounded Packet Queue

The PacketQueue class implements a bounded FIFO queue
with separate producer and consumer indices.

| Parameter | Default |
|---|---:|
| Usable packet capacity | 16 |
| Physical storage slots | 17 |
| Payload size per slot | 24 bytes |
| Preallocated payload storage | 408 bytes |
| Producer | Bluetooth callback |
| Consumer | Application polling context |
| Overflow policy | Drop incoming packet |

The payload storage size excludes Python object overhead,
metadata arrays and queue bookkeeping.

Each slot stores:

- An owned copy of the 24-byte RAWv2 payload.
- Received signal strength.
- Monotonic reception timestamp.

The additional physical slot distinguishes full and
empty states without requiring a shared mutable item
count.

The producer advances only the write index. The consumer
advances only the read index.

The producer publishes a slot after copying the payload
and metadata.

The consumer creates an independent payload copy before
releasing the slot for reuse.

Unread packets are not overwritten when the queue is
full. Incoming packets are rejected and counted instead.

FIFO ordering, source buffer ownership, consumer copy
ownership, index wraparound and overflow behavior have
passed automated validation.

Deliberate queue saturation and subsequent recovery
have also passed physical Pico validation.

The queue is designed for one producer and one consumer
in the intended MicroPython application context. It is
not a general-purpose multithreaded queue and has not
been proven safe for arbitrary hard IRQ execution.

### Receiver Public Interface

The receiver exposes the following application interface:

| Interface | Responsibility |
|---|---|
| BLEReceiver(...) | Construct an inactive receiver |
| start() | Start a new passive scan session |
| stop() | Stop reception and release owned Bluetooth resources |
| is_running() | Report the receiver running state |
| poll() | Process at most one queued packet |
| get_stats() | Return a diagnostic statistics snapshot |

Constructor parameters:

~~~python
BLEReceiver(
    target_mac=None,
    queue_capacity=BLE_QUEUE_CAPACITY,
    ble=None,
    clock=None,
)
~~~

The default target identity is loaded from the local
configuration.

Optional Bluetooth and clock dependencies support
hardware-independent desktop testing.

The default Bluetooth interface is the MicroPython
Bluetooth instance. The default clock uses ticks_ms().

The receiver is inactive immediately after construction.

### Measurement Data Contract

A successful poll() returns the 12 fields produced by
the RAWv2 decoder and two additional reception fields:

| Additional field | Meaning |
|---|---|
| rssi | Received signal strength in dBm |
| received_ms | Monotonic packet reception timestamp |

The timestamp is captured during advertisement reception,
not during subsequent decoding.

The returned measurement dictionary therefore contains
14 fields.

The application must use wraparound-aware monotonic
timing functions when calculating measurement age.

A poll() call returns None when:

- The queue is empty.
- Decoding fails with a supported payload exception.
- The measurement sequence is unavailable.
- The sequence matches the last accepted sequence.

A None result does not necessarily mean that the queue
is empty. Additional packets may remain queued.

Physical measurement range validation belongs to the
separate application validation layer.

### Measurement Sequence Handling

The receiver remembers the last accepted measurement
sequence within the current scan session.

Consecutive advertisements with the same sequence are
counted as duplicate measurements and are not returned
to the application.

The unavailable sequence sentinel is rejected without
changing the last accepted sequence.

A different available sequence is accepted, including
normal sequence counter rollover from 65534 to zero.

This equality-based policy also permits reception after
a sensor restart changes the sequence.

It does not establish chronological ordering, detect
every previously received sequence or independently
identify a sensor reboot.

Sequence tracking is reset when a new receiver session
starts.

Duplicate packets must not refresh application
measurement freshness.

### Bluetooth Lifecycle and Ownership

The receiver assumes exclusive ownership of the
Bluetooth interface while operating and during any
required cleanup retry.

Another Bluetooth user must not take ownership while
receiver cleanup remains incomplete.

Lifecycle methods are called from the application
context, not from the Bluetooth callback.

A new start() call:

1. Returns immediately if the receiver is already running.
2. Retries outstanding owned-resource cleanup if necessary.
3. Rejects an already active externally owned interface.
4. Creates a new PacketQueue instance and resets sequence
   tracking and statistics.
5. Activates Bluetooth and verifies the active state.
6. Registers the receiver IRQ handler.
7. Starts continuous passive scanning.

A stop() call:

1. Marks the receiver as not running.
2. Returns without modifying an interface it does not own.
3. Requests scan termination when Bluetooth is active.
4. Attempts Bluetooth deactivation even if scan stopping fails.
5. Verifies that Bluetooth is inactive.
6. Detaches the IRQ handler using irq(None).
7. Releases ownership after successful resource cleanup.

Queued packets remain available for polling after a
successful stop.

A subsequent start begins a new session and discards
any remaining packets from the previous session.

Repeated successful stop calls are idempotent.

### Lifecycle Error Handling

Startup failures trigger an attempt to release owned
Bluetooth resources.

The original startup exception is preserved even if
cleanup also fails.

Scan termination, deactivation and IRQ cleanup failures
are counted in scan_errors.

When scan termination fails, deactivation is still
attempted.

If both scan termination and resource cleanup fail,
the cleanup exception takes precedence during stop().

Ownership is retained when deactivation or IRQ cleanup
fails so that stop() can be retried.

This recovery model assumes that no other Bluetooth
consumer takes control while cleanup is outstanding.

The receiver is not designed to preserve arbitrary
handlers registered by other consumers on an inactive
Bluetooth interface.

Unexpected scan termination marks the receiver as not
running and increments the scan error counter.

Automatic restart scheduling and recovery backoff
remain responsibilities of the future application
controller.

### IRQ Reference Cleanup

Physical resource diagnostics identified retention of
a stopped receiver through its registered bound IRQ
handler.

The diagnostic sequence demonstrated:

- No cumulative receiver retention across repeated
  create, start, stop and delete cycles.
- An observed retained heap difference of 1,552 bytes
  associated with the most recently registered receiver.
- Recovery of 1,552 bytes after explicit IRQ detachment.

The production shutdown implementation now detaches
the IRQ handler after verified Bluetooth deactivation.

The refined implementation passed automated cleanup
tests and physical resource regression testing without
requiring external IRQ detachment.

The final functional regression recorded an increase
of 1,536 bytes in free heap after deleting the stopped
receiver.

These are sampled heap observations, not exact object
size measurements or proof of complete leak absence.

### Receiver Diagnostic Statistics

The get_stats() interface returns 17 fields.

| Field | Meaning |
|---|---|
| advertisements_received | All received advertisement events |
| rawv2_received | Structurally classified RAWv2 advertisements |
| target_received | Accepted target advertisements before queue insertion |
| other_ruuvi_received | Consistent non-target Ruuvi advertisements |
| address_mismatches | Inconsistent address combinations |
| malformed_packets | Malformed advertisements |
| ignored_packets | Unsupported or unrelated advertisements |
| decoded_packets | Successfully decoded queued packets |
| decode_errors | Supported decoder exceptions |
| new_measurements | Measurements returned by poll() |
| duplicate_measurements | Consecutive duplicate sequences |
| unavailable_sequences | Rejected unavailable sequence values |
| scan_errors | Scan and lifecycle errors |
| queue_capacity | Usable queue capacity |
| queue_depth | Current queued packet count |
| queue_overflows | Incoming packets rejected because the queue was full |
| queue_high_watermark | Maximum observed queue occupancy |

Statistics are reset for each new receiver session.

Live snapshots may reflect ongoing callback activity.
They are not guaranteed to be atomic across all fields.

After reception stops and pending processing completes,
the following accounting relationships apply:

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

These relationships have been verified through automated
tests and physical receiver diagnostics.

### Production Receiver Validation Status

The receiver has passed component-level desktop and
physical MicroPython validation.

The final automated test suite contains 107 tests,
including 77 receiver-related tests, 15 configuration
tests and 15 independent decoder tests.

The 30-minute endurance test was completed before the
final lifecycle and IRQ cleanup refinements.

The refined receiver subsequently passed physical
resource testing, a five-minute continuous reception
test and three restart regression cycles.

The complete application has not yet been integrated.
Receiver behavior during simultaneous production DHT22
acquisition and display rendering remains to be tested.

Outdoor reception range and application-level signal
loss recovery also remain pending.

See [Hardware validation and testing](testing.md) for
detailed test results.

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

The production receiver accepts advertisements from
the dedicated locally configured RuuviTag.

Both the Bluetooth advertisement address and the
embedded RAWv2 MAC address must match the target.

The implemented classifier rejects inconsistent
identity combinations and malformed advertisements.

Advertisements from unrelated Ruuvi identities are
excluded before queue insertion and decoding.

Consecutive duplicate measurement sequences and
unavailable sequence values are rejected during
application-context packet processing.

Normal sequence rollover is supported through
comparison with the last accepted sequence.

A changed sequence following a sensor restart can be
accepted, but sensor restart detection and historical
sequence ordering are not implemented.

The dedicated RuuviTag was activated on 2026-12-15
and named Pico Outdoor in Ruuvi Station.

Preliminary live identity validation and subsequent
production receiver filtering have passed testing.

The actual sensor MAC address must remain in local
device configuration and must not be published in
the repository.

MAC filtering provides sensor selection, not
cryptographic authentication.

The future application must update the outdoor sensor
state only after accepting a valid new measurement.

## Combined Production Sensor Validation

The DHT22 acquisition and BLE receiver modules have
completed simultaneous physical validation.

The earlier BLE-only results remain valid historical
measurements. Statements in those records about pending
DHT22 coexistence describe the earlier validation scope.

The combined test completed 257 successful DHT22
measurements and 809 new RuuviTag measurements across
six physical phases.

The continuous 30-minute phase completed 180 DHT22
measurements and 692 new RuuviTag measurements.

Sampled heap observations stabilized during the
endurance phase. Independent cleanup returned free
heap to 426,880 bytes.

Measurement validation is implemented and validated.
Independent sensor state management and freshness monitoring
are the next implementation priorities.
The full application, display framebuffer, freshness
monitoring and user input have not yet been validated
together with both production acquisition modules.

## Measurement Validation

All acquired measurements must pass sensor-specific
validation before updating application sensor state.

The production validation module is `src/validation.py`.
It is independent of hardware, Bluetooth, display rendering
and persistent application state.

### Responsibility Boundaries

The receiver and decoder already provide:

- Advertisement and payload structure validation.
- Supported data format verification.
- Configured sensor identity filtering.
- Conversion of unavailable RAWv2 fields to None.
- Consecutive duplicate sequence detection.

The validation module provides sensor-specific acceptance
rules for environmental measurements and required metadata.

The future sensor state module will own accepted
measurement storage, failure tracking and last-valid
measurement timestamps.

~~~mermaid
flowchart TD
    DHT["Production DHT22 acquisition"] --> VD["validate_dht22"]
    BLE["Production BLE receiver"] --> VR["validate_ruuvi"]
    VD --> A{"Accepted?"}
    VR --> A
    A -->|Yes| S["Planned sensor state update"]
    A -->|No| E["Planned validation error tracking"]
    E --> K["Preserve last valid measurement"]
    S --> F["Planned freshness monitoring"]
    K --> F
~~~

The acquisition and validation stages are implemented.
The downstream state and freshness stages remain planned.

### Configured Acceptance Limits

| Field | DHT22 | RuuviTag |
| --- | --- | --- |
| temperature | -40 to 80 C | -40 to 85 C |
| humidity | 0 to 100 % | 0 to 100 % |
| pressure | Not required | 300 to 1200 hPa |
| data_format | Not required | Integer 5 |
| measurement_sequence | Not required | Integer 0 to 65534 |
| rssi | Not required | Integer -127 to 20 dBm |
| received_ms | Non-negative integer | Non-negative integer |

The environmental, sequence and RSSI boundaries are
centralized in `src/config.py` and are inclusive.

The pressure range is an application acceptance policy,
not an assertion that the RAWv2 protocol can represent
every value within that range.

The RSSI range is an application metadata acceptance
policy rather than a calibrated signal quality threshold.

Environmental measurements accept exact integer and
floating-point types. Boolean values are excluded.
Ordered range comparisons reject NaN and infinities.

Timestamps, sequence numbers and RSSI require exact
integer types. Timestamp validation does not yet enforce
the native ticks period or calculate measurement age.

### Public Interface

~~~python
validate_dht22(measurement)
validate_ruuvi(measurement)
~~~

Each function returns a two-element tuple:

- `(True, None)` for accepted measurements.
- `(False, reason)` for rejected measurements.

The first invalid required field determines the returned
rejection reason.

| Rejection reason | Meaning |
| --- | --- |
| invalid_measurement | Input is not a dictionary |
| invalid_data_format | RAWv2 format is missing or incorrect |
| invalid_temperature | Temperature is unavailable, invalid or outside range |
| invalid_humidity | Humidity is unavailable, invalid or outside range |
| invalid_pressure | Pressure is unavailable, invalid or outside range |
| invalid_sequence | Sequence is unavailable, invalid or outside range |
| invalid_rssi | RSSI is unavailable, invalid or outside range |
| invalid_timestamp | Timestamp is missing, negative or not an integer |

The DHT22 validator checks temperature, humidity and
timestamp in that order.

The RuuviTag validator checks data format, temperature,
humidity, pressure, sequence, RSSI and timestamp.

Optional RAWv2 fields are not acceptance criteria.
Sensor identity remains the receiver's responsibility.

### State Integration Contract

Validation does not modify the input dictionary,
perform hardware acquisition, track duplicates,
calculate freshness or maintain measurement history.

The caller must distinguish an acquisition poll returning
None from a returned measurement that fails validation.

A rejected measurement must not replace the most recent
valid measurement or refresh its accepted timestamp.

This last-valid-value preservation contract belongs
to the upcoming sensor state implementation.

### Component Validation

The validation module passed 51 permanent unit tests,
243 native MicroPython assertions and 40000 repeated
validation calls.

The combined physical test accepted all 12 DHT22 and
48 RuuviTag measurements over 120 seconds.

The complete Windows regression contains 227 tests.

Full application integration remains pending.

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
| Inactivity timeout | 300 seconds |
| Inactive backlight | 0 percent |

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

### Display Inactivity and Power Saving

The display must automatically become blank after
five minutes without physical button interaction.

Pressing any of the four physical buttons must restore
visible display output and restart the inactivity timer.

The initial implementation approach is to disable
the display backlight without shutting down the Pico
or reinitializing the display hardware.

~~~mermaid
stateDiagram-v2
    [*] --> DISPLAY_ON
    DISPLAY_ON --> DISPLAY_ON: Button press resets timer
    DISPLAY_ON --> DISPLAY_OFF: 300 seconds of inactivity
    DISPLAY_OFF --> DISPLAY_ON: A B X or Y button press
~~~

DISPLAY_ON and DISPLAY_OFF describe display visibility,
not microcontroller power states.

| Component | Display visible | Display blanked |
|---|---|---|
| Pico application loop | Active | Active |
| DHT22 acquisition | Active | Active |
| BLE reception | Active | Active |
| RAWv2 decoding | Active | Active |
| Measurement validation | Active | Active |
| Sensor freshness monitoring | Active | Active |
| Button polling | Active | Active |
| Periodic display rendering | Active | May be suspended |
| Display backlight | Configured brightness | Disabled |

The proposed inactivity control will:

- Start the inactivity timer when the display becomes
  visible during application startup.
- Restart the timer after a recognized button press.
- Disable the backlight when the timeout expires.
- Continue processing measurements while blanked.
- Restore the configured backlight brightness when
  any physical button is pressed.
- Render the latest available sensor state on wake-up.
- Avoid restarting Bluetooth or sensor drivers.
- Handle monotonic timer wraparound correctly.

The display renderer may suspend unnecessary framebuffer
updates while the backlight is disabled.

The framebuffer should remain allocated to avoid
repeated memory allocation and display initialization.

Sensor measurement events must not restart the display
inactivity timer.

Microcontroller deep sleep is not part of this initial
power-saving design.

Complete LCD controller shutdown may be evaluated
separately if additional power savings are required.

Actual current consumption and the power-saving benefit
must be measured on the physical hardware.

This functionality is planned and has not yet been
implemented or validated.

Acceptance tests T26, T27 and T28 are documented in
[Planned Display Power-Saving Validation](testing.md#planned-display-power-saving-validation).

## User Input

The Pico Display Pack 2.0 provides four physical buttons:
A, B, X and Y.

All four buttons must support display wake-up.

| Button | Required wake-up behavior |
|---|---|
| A | Restore display and restart inactivity timer |
| B | Restore display and restart inactivity timer |
| X | Restore display and restart inactivity timer |
| Y | Restore display and restart inactivity timer |

While the display is visible, recognized button presses
will restart the five-minute inactivity timer.

Additional planned button functions include:

- Display view navigation.
- Brightness adjustment.
- Sensor detail views.
- Diagnostic information.

Final navigation and secondary button assignments
have not yet been selected.

Whether a wake-up press also triggers a secondary
button function remains to be decided.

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
sampled free heap of 269,552 bytes with the display,
DHT22 and Bluetooth LE reception active.

The subsequent successful 60-cycle integration test
recorded a minimum sampled free heap of 267,632 bytes.

Both integration tests preceded live RAWv2 decoding.

The two subsequent 60-second live RAWv2 decoding tests
produced identical recorded heap observations:

| Parameter | Result |
|---|---:|
| Initial free heap | 415312 bytes |
| Minimum sampled free heap | 414912 bytes |
| Final free heap | 415008 bytes |
| Maximum sampled reduction | 400 bytes |
| Final heap reduction | 304 bytes |

The live decoding tests did not initialize the display
framebuffer or perform simultaneous DHT22 acquisition.

These results describe separate diagnostic workloads
and must not be interpreted as the measured memory
footprint of the complete production application.

Memory management principles:

- Allocate the display framebuffer once.
- Avoid unbounded packet queues.
- Ensure safe packet ownership transfer.
- Retain the framebuffer during display inactivity.
- Avoid unlimited measurement history.
- Minimize unnecessary temporary objects.
- Avoid repeated initialization of hardware drivers.
- Monitor heap usage during diagnostic testing.
- Evaluate garbage collection behavior during
  long-term operation.

The production receiver uses bounded packet storage
with 17 preallocated payload slots for 16 usable
queue entries.

The 30-minute receiver endurance test recorded:

| Parameter | Result |
|---|---:|
| Initial free heap | 403472 bytes |
| Minimum sampled post-GC heap | 402784 bytes |
| Final free heap | 402896 bytes |
| Maximum sampled reduction | 688 bytes |
| Final heap reduction | 576 bytes |
| Maximum queue occupancy | 2/16 |

This test preceded the final lifecycle and IRQ
cleanup refinements.

Subsequent resource diagnostics identified and corrected
retention of a stopped receiver through its IRQ handler.

The final five-minute reception test and three restart
cycles recorded a maximum queue occupancy of one.

All three restart cycles produced identical sampled
heap measurements.

Deleting the stopped receiver increased free heap by
1536 bytes during the final functional regression.

A separate runtime cleanup check recorded 426880 bytes
of free heap with Bluetooth inactive and an empty
Pico filesystem.

These measurements describe receiver-specific workloads.
They exclude the production display framebuffer and
simultaneous production DHT22 acquisition.

The recorded checkpoints do not establish instantaneous
peak allocation requirements, the final application
memory footprint or complete memory leak absence.

## Configuration Management

Default receiver configuration is implemented in
[src/config.py](../src/config.py).

| Configuration constant | Default |
|---|---:|
| BLE_SCAN_DURATION_MS | 0 (continuous) |
| BLE_SCAN_INTERVAL_US | 30000 |
| BLE_SCAN_WINDOW_US | 30000 |
| BLE_SCAN_ACTIVE | False |
| BLE_QUEUE_CAPACITY | 16 |
| BLE_POLL_INTERVAL_MS | 50 |

The polling interval is an application scheduling
recommendation. The receiver does not schedule its
own poll() calls.

Device-specific sensor identity is maintained in
src/config_local.py using the RUUVI_TARGET_MAC setting.

The local file is excluded from Git version control.

The public template is available in
[src/config_example.py](../src/config_example.py).

The template contains a deliberately invalid placeholder
identity that must be replaced before receiver startup.

The configuration module validates colon-separated
hexadecimal MAC address strings and converts them into
six-byte address values.

Invalid types, malformed addresses, reserved all-zero
and all-ones addresses, and the public placeholder are
rejected.

Missing or incomplete local configuration is reported
rather than silently accepting an arbitrary sensor.

Package-relative desktop imports and direct MicroPython
imports are supported.

The import logic does not assume that MicroPython
defines the __package__ global.

Configuration parameters planned for later modules:

- DHT22 GPIO.
- DHT22 measurement interval.
- Sensor freshness thresholds.
- Display refresh interval.
- Display brightness.
- Display inactivity timeout (300 seconds).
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

Hardware-independent modules are tested using desktop
Python where practical.

Hardware-specific behavior is validated separately on
the physical Pico using reusable diagnostics and
temporary development test scripts.

| Directory | Purpose |
|---|---|
| tests/ | Automated software tests |
| diagnostics/ | Physical hardware validation |
| src/ | Production application |
| tools/ | Development and deployment utilities |

The implemented desktop test suite contains:

| Test component | Tests |
|---|---:|
| RAWv2 decoder | 15 |
| Configuration | 15 |
| Advertisement classifier | 22 |
| Packet queue | 15 |
| Receiver functional behavior | 22 |
| Receiver edge cases | 6 |
| Lifecycle failure handling | 6 |
| IRQ resource management | 6 |
| Total | 107 |

All 107 tests passed the final desktop regression.

The receiver tests use simulated Bluetooth interfaces,
synthetic advertisements and an injectable monotonic
clock.

Fault injection covers scan startup and shutdown
failures, unsuccessful deactivation, cleanup retries
and IRQ detachment failures.

These simulated failures do not establish identical
behavior for every possible physical firmware fault.

Physical validation includes:

- MicroPython import compatibility.
- Live target sensor reception.
- Continuous RAWv2 decoding.
- Deliberate queue saturation and recovery.
- Repeated receiver startup and shutdown.
- A 30-minute receiver endurance test.
- IRQ reference retention diagnostics.
- Resource cleanup regression testing.
- Final five-minute continuous reception.
- Three final restart regression cycles.

The 30-minute test preceded the final lifecycle and
IRQ cleanup refinements.

Remaining planned automated tests include:

- DHT22 acquisition and error handling.
- Physical measurement range validation.
- Independent sensor state management.
- Freshness state transitions.
- Monotonic timer wraparound handling.
- Display inactivity timer behavior.
- Button-triggered display wake-up state transitions.

Complete application integration and long-term
operation must be tested on the physical Pico.

## Implementation Roadmap

| Stage | Implementation |
|---|---|
| 1 | Preserve hardware diagnostics (completed) |
| 2 | Implement RAWv2 decoder and automated tests (completed) |
| 3 | Activate dedicated RuuviTag and validate live decoding (completed) |
| 4 | Implement production Bluetooth receiver and filtering (completed) |
| 5 | Implement DHT22 acquisition (completed) |
| 6 | Implement measurement validation (completed) |
| 7 | Implement independent sensor states |
| 8 | Implement freshness monitoring |
| 9 | Implement application controller |
| 10 | Implement display rendering and inactivity power saving |
| 11 | Implement button handling, display wake-up and LED control |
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
| Preliminary live RAWv2 decoding | Validated |
| Preliminary sensor-specific MAC filtering | Validated |
| Preliminary duplicate sequence detection | Validated |
| Production BLE receiver and decoder integration | Validated at component level |
| Production MAC filtering | Implemented and validated |
| Physical measurement validation | Implemented and validated |
| Production measurement sequence handling | Implemented and validated |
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

### Application Integration

~~~mermaid
flowchart TD
    A["BLE advertisement"] --> B["Production BLE receiver"]
    B --> C["Manufacturer, payload and target identity filtering"]
    C --> Q["Bounded FIFO packet queue"]
    Q --> D["RAWv2 decoder"]
    D --> E["Measurement sequence filtering"]
    E --> R["Measurement and reception metadata"]
    R --> F["Production physical measurement validation"]
    F --> G["Planned sensor state and freshness"]
    G --> I["Planned display rendering"]
~~~

The receiver, classifier, packet queue, decoder and
sequence handling stages have been implemented and
validated at component level.

The receiver copies accepted advertisement payloads
before the Bluetooth callback returns.

The application polling context removes queued packets,
decodes the owned payload and applies measurement
sequence filtering.

The decoder remains independent of Bluetooth hardware
and does not maintain persistent sensor state.

Physical measurement validation is implemented and validated.
The remaining application data flow, including sensor state,
freshness and display rendering, has not yet been implemented.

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

Production BLE reception, local sensor configuration,
target identity filtering, bounded packet ownership
management and duplicate handling have passed
component-level validation.

Production DHT22 acquisition and physical measurement
validation are implemented and validated.

Independent sensor state management and freshness monitoring
will be implemented in the next development stage.

Display integration, inactivity power saving and
button-triggered wake-up remain planned functionality.

The decoder will remain independent of Bluetooth,
display, sensor state and freshness implementations.
