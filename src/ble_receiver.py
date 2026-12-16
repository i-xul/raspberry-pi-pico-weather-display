# SPDX-License-Identifier: MIT

"""Bluetooth LE receiver components for the Pico weather display."""

if globals().get("__package__"):
    from .ruuvi_decoder import (
        MANUFACTURER_ID,
        DATA_FORMAT,
        PAYLOAD_LENGTH,
    )
else:
    from ruuvi_decoder import (
        MANUFACTURER_ID,
        DATA_FORMAT,
        PAYLOAD_LENGTH,
    )


AD_TYPE_MANUFACTURER = 0xFF

PACKET_IGNORED = 0
PACKET_MALFORMED = 1
PACKET_OTHER_RUUVI = 2
PACKET_ADDRESS_MISMATCH = 3
PACKET_TARGET = 4

MAC_LENGTH = 6
RAWV2_MAC_OFFSET = 18
MANUFACTURER_FIELD_LENGTH = 1 + 2 + PAYLOAD_LENGTH


def _address_matches(data, offset, expected):
    """Compare six address bytes without creating a slice."""
    for index in range(MAC_LENGTH):
        if data[offset + index] != expected[index]:
            return False

    return True


def classify_advertisement(address, adv_data, target_mac):
    """Classify a BLE advertisement and locate its RAWv2 payload.

    Return a tuple containing the packet classification and
    the payload offset.

    The payload offset is -1 unless the packet is accepted.

    The caller must copy an accepted payload before the BLE
    callback returns. The advertisement data may be backed
    by a temporary Bluetooth memoryview.
    """
    if len(address) != MAC_LENGTH:
        return PACKET_MALFORMED, -1

    if len(target_mac) != MAC_LENGTH:
        raise ValueError("Invalid target MAC length")

    data_length = len(adv_data)
    position = 0
    payload_offset = -1

    while position < data_length:
        field_length = adv_data[position]

        if field_length == 0:
            # Permit zero padding, but reject nonzero trailing data.
            for index in range(position + 1, data_length):
                if adv_data[index] != 0:
                    return PACKET_MALFORMED, -1

            break

        field_end = position + 1 + field_length

        if field_end > data_length:
            return PACKET_MALFORMED, -1

        ad_type = adv_data[position + 1]

        if ad_type == AD_TYPE_MANUFACTURER:
            if field_length < 3:
                return PACKET_MALFORMED, -1

            company_id = (
                adv_data[position + 2]
                | (adv_data[position + 3] << 8)
            )

            if company_id == MANUFACTURER_ID:
                if field_length < 4:
                    return PACKET_MALFORMED, -1

                candidate_offset = position + 4
                data_format = adv_data[candidate_offset]

                if data_format == DATA_FORMAT:
                    if field_length != MANUFACTURER_FIELD_LENGTH:
                        return PACKET_MALFORMED, -1

                    if payload_offset != -1:
                        # Reject ambiguous multiple RAWv2 fields.
                        return PACKET_MALFORMED, -1

                    payload_offset = candidate_offset

        position = field_end

    if payload_offset == -1:
        return PACKET_IGNORED, -1

    embedded_mac_offset = payload_offset + RAWV2_MAC_OFFSET

    ble_matches = _address_matches(
        address,
        0,
        target_mac,
    )

    embedded_matches = _address_matches(
        adv_data,
        embedded_mac_offset,
        target_mac,
    )

    if ble_matches != embedded_matches:
        return PACKET_ADDRESS_MISMATCH, -1

    if not ble_matches:
        if not _address_matches(
            adv_data,
            embedded_mac_offset,
            address,
        ):
            return PACKET_ADDRESS_MISMATCH, -1

        return PACKET_OTHER_RUUVI, -1

    return PACKET_TARGET, payload_offset


class PacketQueue:
    """Bounded single-producer, single-consumer packet queue.

    One additional physical slot distinguishes a full queue
    from an empty queue without a shared mutable item count.

    Only the producer advances the write index.
    Only the consumer advances the read index.

    The producer publishes a slot only after copying all data.
    The consumer releases a slot only after copying all data.

    This queue is intended for a single MicroPython application
    context and its BLE callback, not arbitrary multithreading.
    """

    def __init__(self, capacity):
        if type(capacity) is not int:
            raise TypeError("Queue capacity must be an integer")

        if capacity < 1:
            raise ValueError("Queue capacity must be positive")

        self.capacity = capacity
        self._slot_count = capacity + 1

        self._payloads = [
            bytearray(PAYLOAD_LENGTH)
            for _ in range(self._slot_count)
        ]

        self._rssi = [0] * self._slot_count
        self._received_ms = [0] * self._slot_count

        self._read_index = 0
        self._write_index = 0

        self.overflows = 0
        self.high_watermark = 0

    def _next_index(self, index):
        index += 1

        if index == self._slot_count:
            return 0

        return index

    def __len__(self):
        """Return the observed number of queued packets."""
        write_index = self._write_index
        read_index = self._read_index

        return (
            write_index - read_index
        ) % self._slot_count

    def push(self, data, offset, rssi, received_ms):
        """Copy one RAWv2 payload into an available slot.

        Return False if the queue is full.
        Never overwrite an unread packet.

        This method is called only by the producer.
        """
        if offset < 0:
            raise ValueError("Invalid payload offset")

        if offset + PAYLOAD_LENGTH > len(data):
            raise ValueError("Incomplete RAWv2 payload")

        write_index = self._write_index
        next_index = self._next_index(write_index)
        read_index = self._read_index

        if next_index == read_index:
            self.overflows += 1
            return False

        destination = self._payloads[write_index]

        for index in range(PAYLOAD_LENGTH):
            destination[index] = data[offset + index]

        self._rssi[write_index] = rssi
        self._received_ms[write_index] = received_ms

        # Publish only after the entire slot is ready.
        self._write_index = next_index

        occupancy = (
            next_index - read_index
        ) % self._slot_count

        if occupancy > self.high_watermark:
            self.high_watermark = occupancy

        return True

    def pop(self):
        """Return an owned payload and its reception metadata.

        Return None if the queue is empty.

        This method is called only by the consumer.
        """
        read_index = self._read_index

        if read_index == self._write_index:
            return None

        packet = (
            bytes(self._payloads[read_index]),
            self._rssi[read_index],
            self._received_ms[read_index],
        )

        # Release only after the consumer owns the data.
        self._read_index = self._next_index(read_index)

        return packet


if globals().get("__package__"):
    from .config import (
        BLE_SCAN_DURATION_MS,
        BLE_SCAN_INTERVAL_US,
        BLE_SCAN_WINDOW_US,
        BLE_SCAN_ACTIVE,
        BLE_QUEUE_CAPACITY,
        load_target_mac,
    )
    from .ruuvi_decoder import decode_rawv2
else:
    from config import (
        BLE_SCAN_DURATION_MS,
        BLE_SCAN_INTERVAL_US,
        BLE_SCAN_WINDOW_US,
        BLE_SCAN_ACTIVE,
        BLE_QUEUE_CAPACITY,
        load_target_mac,
    )
    from ruuvi_decoder import decode_rawv2


IRQ_SCAN_RESULT = 5
IRQ_SCAN_DONE = 6

STAT_NAMES = (
    "advertisements_received",
    "rawv2_received",
    "target_received",
    "other_ruuvi_received",
    "address_mismatches",
    "malformed_packets",
    "ignored_packets",
    "decoded_packets",
    "decode_errors",
    "new_measurements",
    "duplicate_measurements",
    "unavailable_sequences",
    "scan_errors",
)


class BLEReceiver:
    """Continuous passive receiver for one configured RuuviTag.

    The BLE callback filters and queues advertisements.
    The application calls poll() to decode queued packets.

    A receiver owns the Bluetooth interface exclusively.
    Lifecycle methods must be called by the application,
    never by the BLE callback.

    Optional BLE and clock dependencies allow desktop tests.
    """

    def __init__(
        self,
        target_mac=None,
        queue_capacity=BLE_QUEUE_CAPACITY,
        ble=None,
        clock=None,
    ):
        if target_mac is None:
            target_mac = load_target_mac()

        if not isinstance(target_mac, bytes):
            raise TypeError("Target MAC must be bytes")

        if len(target_mac) != MAC_LENGTH:
            raise ValueError("Invalid target MAC length")

        if target_mac in (
            b"\x00" * MAC_LENGTH,
            b"\xff" * MAC_LENGTH,
            b"\xc0\x00\x00\x00\x00\x01",
        ):
            raise ValueError("Invalid or placeholder target MAC")

        self._target_mac = target_mac
        self._queue_capacity = queue_capacity
        self._queue = PacketQueue(queue_capacity)

        if ble is None:
            import bluetooth
            ble = bluetooth.BLE()

        if clock is None:
            from time import ticks_ms
            clock = ticks_ms

        self._ble = ble
        self._clock = clock
        self._running = False
        self._owns_ble = False
        self._last_sequence = None
        self._stats = {
            name: 0 for name in STAT_NAMES
        }

    def start(self):
        """Start a new continuous passive scan session."""
        if self._running:
            return

        if self._owns_ble:
            self.stop()

        if self._ble.active():
            raise RuntimeError("Bluetooth interface is already active")

        self._queue = PacketQueue(self._queue_capacity)
        self._last_sequence = None
        self._stats = {
            name: 0 for name in STAT_NAMES
        }

        self._owns_ble = True

        try:
            self._ble.active(True)

            if not self._ble.active():
                raise RuntimeError("Bluetooth activation failed")

            self._ble.irq(self._irq_handler)

            self._running = True

            self._ble.gap_scan(
                BLE_SCAN_DURATION_MS,
                BLE_SCAN_INTERVAL_US,
                BLE_SCAN_WINDOW_US,
                BLE_SCAN_ACTIVE,
            )

            if not self._running:
                raise RuntimeError("BLE scan ended during startup")

        except Exception:
            if self._running:
                self._stats["scan_errors"] += 1
            elif self._stats["scan_errors"] == 0:
                self._stats["scan_errors"] += 1

            try:
                self.stop()
            except Exception:
                # Cleanup failures are counted by stop().
                # Preserve the original startup exception.
                pass

            raise

    def stop(self):
        """Stop scanning and deactivate the owned BLE interface.

        Pending packets remain available for polling.
        A subsequent start() begins with an empty queue.
        """
        self._running = False

        if not self._owns_ble:
            return

        scan_stop_error = None

        try:
            if self._ble.active():
                self._ble.gap_scan(None)

        except Exception as error:
            self._stats["scan_errors"] += 1
            scan_stop_error = error

        finally:
            try:
                self._ble.active(False)

                if self._ble.active():
                    raise RuntimeError(
                        "Bluetooth deactivation failed"
                    )

                # Release the bound IRQ handler after deactivation.
                # Retain ownership if cleanup fails so stop() can retry.
                self._ble.irq(None)

                self._owns_ble = False

            except Exception:
                self._stats["scan_errors"] += 1
                raise

        if scan_stop_error is not None:
            raise scan_stop_error

    def is_running(self):
        """Return whether the scan session is running."""
        return self._running

    def _irq_handler(self, event, data):
        """Filter advertisements and copy accepted packets."""
        if event == IRQ_SCAN_DONE:
            if self._running:
                self._running = False
                self._stats["scan_errors"] += 1

            return

        if event != IRQ_SCAN_RESULT or not self._running:
            return

        received_ms = self._clock()

        addr_type, address, adv_type, rssi, adv_data = data

        self._stats["advertisements_received"] += 1

        classification, offset = classify_advertisement(
            address,
            adv_data,
            self._target_mac,
        )

        if classification == PACKET_MALFORMED:
            self._stats["malformed_packets"] += 1
            return

        if classification == PACKET_IGNORED:
            self._stats["ignored_packets"] += 1
            return

        self._stats["rawv2_received"] += 1

        if classification == PACKET_OTHER_RUUVI:
            self._stats["other_ruuvi_received"] += 1
            return

        if classification == PACKET_ADDRESS_MISMATCH:
            self._stats["address_mismatches"] += 1
            return

        if classification == PACKET_TARGET:
            self._stats["target_received"] += 1

            self._queue.push(
                adv_data,
                offset,
                rssi,
                received_ms,
            )

    def poll(self):
        """Process at most one queued packet.

        Return a new decoded measurement with reception metadata,
        or None if no new measurement is available.

        Physical measurement range validation belongs to the
        application validation layer.
        """
        packet = self._queue.pop()

        if packet is None:
            return None

        payload, rssi, received_ms = packet

        try:
            measurement = decode_rawv2(payload)

        except (TypeError, ValueError):
            self._stats["decode_errors"] += 1
            return None

        self._stats["decoded_packets"] += 1

        sequence = measurement["measurement_sequence"]

        if sequence is None:
            self._stats["unavailable_sequences"] += 1
            return None

        if sequence == self._last_sequence:
            self._stats["duplicate_measurements"] += 1
            return None

        measurement["rssi"] = rssi
        measurement["received_ms"] = received_ms

        self._last_sequence = sequence
        self._stats["new_measurements"] += 1

        return measurement

    def get_stats(self):
        """Return a diagnostic snapshot of the current session."""
        stats = dict(self._stats)

        stats["queue_capacity"] = self._queue.capacity
        stats["queue_depth"] = len(self._queue)
        stats["queue_overflows"] = self._queue.overflows
        stats["queue_high_watermark"] = self._queue.high_watermark

        return stats
