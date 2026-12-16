# SPDX-License-Identifier: MIT

"""Unit tests for the Bluetooth LE receiver."""

import unittest

from src.ble_receiver import (
    PACKET_IGNORED,
    PACKET_MALFORMED,
    PACKET_OTHER_RUUVI,
    PACKET_ADDRESS_MISMATCH,
    PACKET_TARGET,
    BLEReceiver,
    IRQ_SCAN_RESULT,
    IRQ_SCAN_DONE,
    PacketQueue,
    classify_advertisement,
)

from src.ruuvi_decoder import PAYLOAD_LENGTH, decode_rawv2


# Synthetic sensor addresses used exclusively for testing.
TARGET_MAC = bytes.fromhex("C00000000002")
OTHER_MAC = bytes.fromhex("C00000000003")
THIRD_MAC = bytes.fromhex("C00000000004")

# Official RAWv2 reference vector.
REFERENCE_PAYLOAD = bytes.fromhex(
    "0512FC5394C37C0004FFFC040CAC364200CDCBB8334C884F"
)

FLAGS = bytes.fromhex("020106")


def make_payload(sequence=205, address=TARGET_MAC):
    """Build a RAWv2 test payload with a synthetic address."""
    payload = bytearray(REFERENCE_PAYLOAD)
    payload[16:18] = sequence.to_bytes(2, "big")
    payload[18:24] = address

    return bytes(payload)


def manufacturer_field(payload, company=b"\x99\x04"):
    """Build a manufacturer-specific advertising field."""
    return (
        bytes((len(payload) + 3, 0xFF))
        + company
        + payload
    )


def make_advertisement(sequence=205, address=TARGET_MAC):
    """Build a complete synthetic RAWv2 advertisement."""
    return FLAGS + manufacturer_field(
        make_payload(sequence, address)
    )


class TestPacketClassifier(unittest.TestCase):

    def setUp(self):
        self.target_payload = make_payload()
        self.other_payload = make_payload(address=OTHER_MAC)

        self.target_field = manufacturer_field(
            self.target_payload
        )

        self.other_field = manufacturer_field(
            self.other_payload
        )

        self.target_adv = FLAGS + self.target_field
        self.other_adv = FLAGS + self.other_field

    def assert_classification(
        self,
        address,
        advertisement,
        expected,
        offset=-1,
    ):
        result = classify_advertisement(
            address,
            advertisement,
            TARGET_MAC,
        )

        self.assertEqual(result, (expected, offset))

        if expected == PACKET_TARGET:
            self.assertEqual(
                bytes(
                    advertisement[
                        offset:offset + PAYLOAD_LENGTH
                    ]
                ),
                self.target_payload,
            )

    def test_valid_target_advertisement(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_adv,
            PACKET_TARGET,
            7,
        )

    def test_valid_target_without_flags(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_field,
            PACKET_TARGET,
            4,
        )

    def test_memoryview_input(self):
        self.assert_classification(
            memoryview(TARGET_MAC),
            memoryview(self.target_adv),
            PACKET_TARGET,
            7,
        )

    def test_other_ruuvi_sensor(self):
        self.assert_classification(
            OTHER_MAC,
            self.other_adv,
            PACKET_OTHER_RUUVI,
        )

    def test_target_ble_with_other_embedded_address(self):
        self.assert_classification(
            TARGET_MAC,
            self.other_adv,
            PACKET_ADDRESS_MISMATCH,
        )

    def test_other_ble_with_target_embedded_address(self):
        self.assert_classification(
            OTHER_MAC,
            self.target_adv,
            PACKET_ADDRESS_MISMATCH,
        )

    def test_two_different_non_target_addresses(self):
        self.assert_classification(
            THIRD_MAC,
            self.other_adv,
            PACKET_ADDRESS_MISMATCH,
        )

    def test_empty_advertisement(self):
        self.assert_classification(
            TARGET_MAC,
            b"",
            PACKET_IGNORED,
        )

    def test_flags_only(self):
        self.assert_classification(
            TARGET_MAC,
            FLAGS,
            PACKET_IGNORED,
        )

    def test_different_manufacturer(self):
        advertisement = manufacturer_field(
            self.target_payload,
            b"\x34\x12",
        )

        self.assert_classification(
            TARGET_MAC,
            advertisement,
            PACKET_IGNORED,
        )

    def test_unsupported_ruuvi_data_format(self):
        advertisement = manufacturer_field(
            b"\x03" + self.target_payload[1:]
        )

        self.assert_classification(
            TARGET_MAC,
            advertisement,
            PACKET_IGNORED,
        )

    def test_truncated_advertisement(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_adv[:-1],
            PACKET_MALFORMED,
        )

    def test_short_rawv2_payload(self):
        self.assert_classification(
            TARGET_MAC,
            manufacturer_field(self.target_payload[:-1]),
            PACKET_MALFORMED,
        )

    def test_long_rawv2_payload(self):
        self.assert_classification(
            TARGET_MAC,
            manufacturer_field(
                self.target_payload + b"\x00"
            ),
            PACKET_MALFORMED,
        )

    def test_incomplete_manufacturer_identifier(self):
        self.assert_classification(
            TARGET_MAC,
            b"\x02\xff\x99",
            PACKET_MALFORMED,
        )

    def test_missing_ruuvi_data_format(self):
        self.assert_classification(
            TARGET_MAC,
            b"\x03\xff\x99\x04",
            PACKET_MALFORMED,
        )

    def test_invalid_ble_address_length(self):
        self.assert_classification(
            TARGET_MAC[:-1],
            self.target_adv,
            PACKET_MALFORMED,
        )

    def test_valid_zero_padding(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_adv + b"\x00\x00",
            PACKET_TARGET,
            7,
        )

    def test_invalid_data_after_zero_terminator(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_adv + b"\x00\x01",
            PACKET_MALFORMED,
        )

    def test_multiple_rawv2_fields(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_field + self.target_field,
            PACKET_MALFORMED,
        )

    def test_malformed_trailing_field(self):
        self.assert_classification(
            TARGET_MAC,
            self.target_adv + b"\x05\x09",
            PACKET_MALFORMED,
        )

    def test_invalid_target_configuration(self):
        with self.assertRaises(ValueError):
            classify_advertisement(
                TARGET_MAC,
                self.target_adv,
                TARGET_MAC[:-1],
            )


class TestPacketQueue(unittest.TestCase):

    def setUp(self):
        self.queue = PacketQueue(16)
        self.payload = make_payload()

    def test_empty_queue_initialization(self):
        self.assertEqual(self.queue.capacity, 16)
        self.assertEqual(len(self.queue), 0)
        self.assertIsNone(self.queue.pop())
        self.assertEqual(self.queue.overflows, 0)
        self.assertEqual(self.queue.high_watermark, 0)

    def test_preallocated_payload_storage(self):
        self.assertEqual(len(self.queue._payloads), 17)

        for slot in self.queue._payloads:
            self.assertIsInstance(slot, bytearray)
            self.assertEqual(len(slot), PAYLOAD_LENGTH)

    def test_single_packet_round_trip(self):
        self.assertTrue(
            self.queue.push(self.payload, 0, -53, 1000)
        )

        self.assertEqual(len(self.queue), 1)

        self.assertEqual(
            self.queue.pop(),
            (self.payload, -53, 1000),
        )

        self.assertEqual(len(self.queue), 0)
        self.assertIsNone(self.queue.pop())

    def test_full_usable_capacity(self):
        for index in range(16):
            self.assertTrue(
                self.queue.push(
                    self.payload,
                    0,
                    -50 - index,
                    index * 100,
                )
            )

        self.assertEqual(len(self.queue), 16)
        self.assertEqual(self.queue.high_watermark, 16)

    def test_overflow_rejection(self):
        for index in range(16):
            self.assertTrue(
                self.queue.push(self.payload, 0, -60, index)
            )

        self.assertFalse(
            self.queue.push(self.payload, 0, -99, 9999)
        )

        self.assertEqual(self.queue.overflows, 1)
        self.assertEqual(len(self.queue), 16)

    def test_fifo_ordering_and_overflow_preservation(self):
        for index in range(16):
            payload = make_payload(sequence=index)

            self.assertTrue(
                self.queue.push(
                    payload,
                    0,
                    -50 - index,
                    index * 100,
                )
            )

        self.assertFalse(
            self.queue.push(
                make_payload(sequence=999),
                0,
                -99,
                9999,
            )
        )

        for index in range(16):
            self.assertEqual(
                self.queue.pop(),
                (
                    make_payload(sequence=index),
                    -50 - index,
                    index * 100,
                ),
            )

        self.assertIsNone(self.queue.pop())

    def test_circular_index_round_trips(self):
        for index in range(1000):
            self.assertTrue(
                self.queue.push(self.payload, 0, -60, index)
            )

            self.assertEqual(
                self.queue.pop(),
                (self.payload, -60, index),
            )

        self.assertEqual(len(self.queue), 0)
        self.assertEqual(self.queue.overflows, 0)
        self.assertEqual(self.queue.high_watermark, 1)

    def test_full_queue_wraparound_cycles(self):
        for cycle in range(100):
            for index in range(16):
                timestamp = cycle * 16 + index

                self.assertTrue(
                    self.queue.push(
                        self.payload,
                        0,
                        -60,
                        timestamp,
                    )
                )

            self.assertEqual(len(self.queue), 16)

            for index in range(16):
                timestamp = cycle * 16 + index

                self.assertEqual(
                    self.queue.pop(),
                    (self.payload, -60, timestamp),
                )

            self.assertEqual(len(self.queue), 0)

        self.assertEqual(self.queue.overflows, 0)
        self.assertEqual(self.queue.high_watermark, 16)

    def test_producer_source_buffer_ownership(self):
        source = bytearray(self.payload)

        self.assertTrue(
            self.queue.push(
                memoryview(source),
                0,
                -58,
                2000,
            )
        )

        source[:] = bytes(PAYLOAD_LENGTH)

        self.assertEqual(
            self.queue.pop(),
            (self.payload, -58, 2000),
        )

    def test_consumer_ownership_after_slot_reuse(self):
        queue = PacketQueue(1)

        self.assertTrue(
            queue.push(self.payload, 0, -55, 3000)
        )

        owned_packet = queue.pop()
        replacement = bytes(PAYLOAD_LENGTH)

        for index in range(10):
            self.assertTrue(
                queue.push(replacement, 0, -80, index)
            )

            self.assertEqual(
                queue.pop(),
                (replacement, -80, index),
            )

        self.assertEqual(
            owned_packet,
            (self.payload, -55, 3000),
        )

    def test_minimum_queue_capacity(self):
        queue = PacketQueue(1)

        self.assertTrue(
            queue.push(self.payload, 0, -55, 4000)
        )

        self.assertFalse(
            queue.push(self.payload, 0, -56, 4001)
        )

        self.assertEqual(len(queue), 1)

        self.assertEqual(
            queue.pop(),
            (self.payload, -55, 4000),
        )

        self.assertIsNone(queue.pop())
        self.assertEqual(queue.overflows, 1)
        self.assertEqual(queue.high_watermark, 1)

    def test_invalid_payload_offset_rejection(self):
        for offset in (-1, 1, 100):
            with self.subTest(offset=offset):
                with self.assertRaises(ValueError):
                    self.queue.push(
                        self.payload,
                        offset,
                        -60,
                        0,
                    )

        self.assertEqual(len(self.queue), 0)

    def test_invalid_queue_capacity_rejection(self):
        for capacity in (0, -1, None, 1.5, True):
            with self.subTest(capacity=capacity):
                with self.assertRaises((TypeError, ValueError)):
                    PacketQueue(capacity)

    def test_classifier_queue_decoder_integration(self):
        advertisement = make_advertisement()

        classification, offset = classify_advertisement(
            TARGET_MAC,
            advertisement,
            TARGET_MAC,
        )

        self.assertEqual(classification, PACKET_TARGET)

        self.assertTrue(
            self.queue.push(
                advertisement,
                offset,
                -53,
                5000,
            )
        )

        payload, rssi, received_ms = self.queue.pop()

        measurement = decode_rawv2(payload)

        self.assertEqual(measurement["temperature"], 24.3)
        self.assertEqual(measurement["humidity"], 53.49)
        self.assertEqual(measurement["pressure"], 1000.44)
        self.assertEqual(measurement["measurement_sequence"], 205)

        self.assertEqual(
            measurement["mac_address"],
            "C0:00:00:00:00:02",
        )

        self.assertEqual(rssi, -53)
        self.assertEqual(received_ms, 5000)
        self.assertIsNone(self.queue.pop())

    def test_mixed_workload(self):
        expected = []
        accepted = 0
        rejected = 0
        consumed = 0

        for index in range(5000):
            payload = make_payload(sequence=index)

            if self.queue.push(payload, 0, -60, index):
                expected.append((payload, -60, index))
                accepted += 1
            else:
                rejected += 1

            if index % 3 == 0:
                self.assertEqual(
                    self.queue.pop(),
                    expected.pop(0),
                )

                consumed += 1

            self.assertEqual(
                len(self.queue),
                len(expected),
            )

            self.assertLessEqual(len(self.queue), 16)

        while expected:
            self.assertEqual(
                self.queue.pop(),
                expected.pop(0),
            )

            consumed += 1

        self.assertIsNone(self.queue.pop())
        self.assertEqual(accepted, consumed)
        self.assertEqual(accepted + rejected, 5000)
        self.assertEqual(self.queue.overflows, rejected)
        self.assertEqual(self.queue.high_watermark, 16)
        self.assertEqual(accepted, 1683)
        self.assertEqual(rejected, 3317)


class FakeBLE:
    """Minimal Bluetooth interface simulator for desktop tests."""

    def __init__(self):
        self.enabled = False
        self.handler = None
        self.scan_calls = []
        self.fail_scan = False

    def active(self, value=None):
        if value is not None:
            self.enabled = bool(value)

        return self.enabled

    def irq(self, handler):
        self.handler = handler

    def gap_scan(self, *args):
        self.scan_calls.append(args)

        if args[0] is None:
            if self.handler is not None:
                self.handler(IRQ_SCAN_DONE, None)

        elif self.fail_scan:
            raise RuntimeError("Simulated scan failure")

    def emit(self, address, advertisement, rssi=-53):
        self.handler(
            IRQ_SCAN_RESULT,
            (
                1,
                memoryview(address),
                0,
                rssi,
                memoryview(advertisement),
            ),
        )

    def finish_scan(self):
        self.handler(IRQ_SCAN_DONE, None)


class TestBLEReceiver(unittest.TestCase):

    def setUp(self):
        self.ble = FakeBLE()
        self.now = 1000

        self.receiver = BLEReceiver(
            target_mac=TARGET_MAC,
            ble=self.ble,
            clock=lambda: self.now,
        )

        self.addCleanup(self.receiver.stop)

    def emit(self, sequence=205, rssi=-53):
        self.ble.emit(
            TARGET_MAC,
            make_advertisement(sequence),
            rssi,
        )

    def test_inactive_initialization(self):
        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertIsNone(self.receiver.poll())

    def test_continuous_passive_scan_startup(self):
        self.receiver.start()

        self.assertTrue(self.receiver.is_running())
        self.assertTrue(self.ble.active())

        self.assertEqual(
            self.ble.scan_calls,
            [(0, 30000, 30000, False)],
        )

    def test_repeated_start_is_idempotent(self):
        self.receiver.start()
        self.receiver.start()

        self.assertEqual(len(self.ble.scan_calls), 1)
        self.assertTrue(self.receiver.is_running())

    def test_packet_processing_and_reception_timestamp(self):
        self.receiver.start()
        self.emit()

        self.now = 1500

        measurement = self.receiver.poll()

        self.assertIsNotNone(measurement)
        self.assertEqual(len(measurement), 14)

        self.assertEqual(measurement["temperature"], 24.3)
        self.assertEqual(measurement["humidity"], 53.49)
        self.assertEqual(measurement["pressure"], 1000.44)
        self.assertEqual(measurement["measurement_sequence"], 205)

        self.assertEqual(
            measurement["mac_address"],
            "C0:00:00:00:00:02",
        )

        self.assertEqual(measurement["rssi"], -53)
        self.assertEqual(measurement["received_ms"], 1000)

    def test_duplicate_sequence_rejection(self):
        self.receiver.start()

        self.emit(205)
        first = self.receiver.poll()

        self.now = 2000

        self.emit(205)
        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(first["received_ms"], 1000)
        self.assertEqual(stats["duplicate_measurements"], 1)
        self.assertEqual(stats["new_measurements"], 1)
        self.assertEqual(stats["decoded_packets"], 2)

    def test_new_sequence_acceptance(self):
        self.receiver.start()

        self.emit(205)
        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            205,
        )

        self.emit(206)
        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            206,
        )

        self.assertEqual(
            self.receiver.get_stats()["new_measurements"],
            2,
        )

    def test_sequence_wraparound(self):
        self.receiver.start()

        for sequence in (65533, 65534, 0, 1):
            self.emit(sequence)

            self.assertEqual(
                self.receiver.poll()["measurement_sequence"],
                sequence,
            )

        self.assertEqual(
            self.receiver.get_stats()["new_measurements"],
            4,
        )

    def test_unavailable_sequence_rejection(self):
        self.receiver.start()

        self.emit(65535)

        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["unavailable_sequences"], 1)
        self.assertEqual(stats["new_measurements"], 0)

    def test_other_sensor_filtering(self):
        self.receiver.start()

        self.ble.emit(
            OTHER_MAC,
            make_advertisement(address=OTHER_MAC),
        )

        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["other_ruuvi_received"], 1)
        self.assertEqual(stats["target_received"], 0)
        self.assertEqual(stats["queue_depth"], 0)

    def test_address_mismatch_rejection(self):
        self.receiver.start()

        self.ble.emit(
            TARGET_MAC,
            make_advertisement(address=OTHER_MAC),
        )

        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["address_mismatches"], 1)
        self.assertEqual(stats["target_received"], 0)

    def test_malformed_and_unrelated_packets(self):
        self.receiver.start()

        self.ble.emit(TARGET_MAC, b"\x05\xff")
        self.ble.emit(TARGET_MAC, FLAGS)

        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["malformed_packets"], 1)
        self.assertEqual(stats["ignored_packets"], 1)
        self.assertEqual(stats["advertisements_received"], 2)
        self.assertEqual(stats["rawv2_received"], 0)

    def test_diagnostic_counter_consistency(self):
        self.receiver.start()

        for sequence in (205, 205, 206, 65534, 0, 65535):
            self.emit(sequence)
            self.receiver.poll()

        self.ble.emit(
            OTHER_MAC,
            make_advertisement(address=OTHER_MAC),
        )

        self.ble.emit(
            TARGET_MAC,
            make_advertisement(address=OTHER_MAC),
        )

        self.ble.emit(TARGET_MAC, b"\x05\xff")
        self.ble.emit(TARGET_MAC, FLAGS)

        stats = self.receiver.get_stats()

        expected = {
            "advertisements_received": 10,
            "rawv2_received": 8,
            "target_received": 6,
            "other_ruuvi_received": 1,
            "address_mismatches": 1,
            "malformed_packets": 1,
            "ignored_packets": 1,
            "decoded_packets": 6,
            "decode_errors": 0,
            "new_measurements": 4,
            "duplicate_measurements": 1,
            "unavailable_sequences": 1,
            "scan_errors": 0,
            "queue_capacity": 16,
            "queue_depth": 0,
            "queue_overflows": 0,
            "queue_high_watermark": 1,
        }

        self.assertEqual(stats, expected)

    def test_receiver_queue_overflow_handling(self):
        self.receiver.start()

        for sequence in range(300, 320):
            self.emit(sequence)

        stats = self.receiver.get_stats()

        self.assertEqual(stats["queue_depth"], 16)
        self.assertEqual(stats["queue_high_watermark"], 16)
        self.assertEqual(stats["queue_overflows"], 4)

        for sequence in range(300, 316):
            self.assertEqual(
                self.receiver.poll()["measurement_sequence"],
                sequence,
            )

        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["target_received"], 20)
        self.assertEqual(stats["decoded_packets"], 16)
        self.assertEqual(stats["new_measurements"], 16)
        self.assertEqual(stats["queue_depth"], 0)
        self.assertEqual(stats["queue_overflows"], 4)

    def test_independent_diagnostic_snapshot(self):
        self.receiver.start()

        self.emit()
        self.receiver.poll()

        snapshot = self.receiver.get_stats()
        snapshot["new_measurements"] = -1

        self.assertEqual(
            self.receiver.get_stats()["new_measurements"],
            1,
        )

    def test_controlled_receiver_shutdown(self):
        self.receiver.start()
        self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertEqual(self.ble.scan_calls[-1], (None,))

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            0,
        )

    def test_repeated_stop_is_idempotent(self):
        self.receiver.start()
        self.receiver.stop()

        call_count = len(self.ble.scan_calls)

        self.receiver.stop()

        self.assertEqual(
            len(self.ble.scan_calls),
            call_count,
        )

    def test_late_advertisement_ignored_after_shutdown(self):
        self.receiver.start()

        # Preserve the callback to simulate an already queued IRQ.
        late_handler = self.ble.handler

        self.assertIsNotNone(late_handler)

        self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertIsNone(self.ble.handler)

        before = self.receiver.get_stats()

        late_handler(
            IRQ_SCAN_RESULT,
            (
                1,
                memoryview(TARGET_MAC),
                0,
                -53,
                memoryview(make_advertisement(400)),
            ),
        )

        self.assertIsNone(self.receiver.poll())

        self.assertEqual(
            self.receiver.get_stats(),
            before,
        )

        self.assertEqual(
            self.receiver.get_stats()["queue_depth"],
            0,
        )

        self.assertIsNone(self.ble.handler)

    def test_clean_restart_and_sequence_reset(self):
        self.receiver.start()

        self.emit(315)
        self.receiver.poll()

        for sequence in range(400, 420):
            self.emit(sequence)

        self.assertEqual(
            self.receiver.get_stats()["queue_overflows"],
            4,
        )

        self.receiver.stop()
        self.receiver.start()

        stats = self.receiver.get_stats()

        self.assertEqual(stats["queue_depth"], 0)
        self.assertEqual(stats["new_measurements"], 0)
        self.assertEqual(stats["queue_overflows"], 0)
        self.assertEqual(stats["queue_high_watermark"], 0)
        self.assertEqual(stats["advertisements_received"], 0)

        self.emit(315)

        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            315,
        )

    def test_unexpected_scan_termination(self):
        self.receiver.start()
        self.ble.finish_scan()

        self.assertFalse(self.receiver.is_running())

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

        self.receiver.stop()

        self.assertFalse(self.ble.active())

    def test_startup_failure_cleanup(self):
        self.ble.fail_scan = True

        with self.assertRaises(RuntimeError):
            self.receiver.start()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

    def test_existing_bluetooth_owner_protection(self):
        self.ble.active(True)

        with self.assertRaises(RuntimeError):
            self.receiver.start()

        self.assertTrue(self.ble.active())

        self.receiver.stop()

        self.assertTrue(self.ble.active())

        self.ble.active(False)

    def test_invalid_receiver_configuration(self):
        invalid_values = (
            b"",
            b"\x00" * 6,
            b"\xff" * 6,
            bytes.fromhex("C00000000001"),
            "invalid",
        )

        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises((TypeError, ValueError)):
                    BLEReceiver(
                        target_mac=value,
                        ble=self.ble,
                        clock=lambda: self.now,
                    )


class TestBLEReceiverEdgeCases(unittest.TestCase):

    def setUp(self):
        self.ble = FakeBLE()
        self.now = 1000

        self.receiver = BLEReceiver(
            target_mac=TARGET_MAC,
            ble=self.ble,
            clock=lambda: self.now,
        )

        self.addCleanup(self.receiver.stop)

    def emit(self, sequence=205):
        self.ble.emit(
            TARGET_MAC,
            make_advertisement(sequence),
        )

    def assert_decoder_error_recovery(self, exception):
        from unittest.mock import patch

        self.receiver.start()

        self.emit(205)
        self.emit(206)

        with patch(
            "src.ble_receiver.decode_rawv2",
            side_effect=exception,
        ):
            self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["decode_errors"], 1)
        self.assertEqual(stats["new_measurements"], 0)
        self.assertEqual(stats["queue_depth"], 1)
        self.assertTrue(self.receiver.is_running())

        measurement = self.receiver.poll()

        self.assertIsNotNone(measurement)
        self.assertEqual(
            measurement["measurement_sequence"],
            206,
        )

        stats = self.receiver.get_stats()

        self.assertEqual(stats["decode_errors"], 1)
        self.assertEqual(stats["new_measurements"], 1)
        self.assertEqual(stats["queue_depth"], 0)

    def test_decoder_value_error_recovery(self):
        self.assert_decoder_error_recovery(
            ValueError("Simulated invalid payload")
        )

    def test_decoder_type_error_recovery(self):
        self.assert_decoder_error_recovery(
            TypeError("Simulated invalid payload type")
        )

    def test_buffered_duplicate_sequence_handling(self):
        self.receiver.start()

        for sequence in (205, 205, 205, 206):
            self.emit(sequence)

        self.assertEqual(
            self.receiver.get_stats()["queue_depth"],
            4,
        )

        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            205,
        )

        self.assertIsNone(self.receiver.poll())
        self.assertIsNone(self.receiver.poll())

        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            206,
        )

        self.assertIsNone(self.receiver.poll())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["decoded_packets"], 4)
        self.assertEqual(stats["new_measurements"], 2)
        self.assertEqual(stats["duplicate_measurements"], 2)
        self.assertEqual(stats["queue_depth"], 0)

    def test_unavailable_sequence_preserves_last_sequence(self):
        self.receiver.start()

        self.emit(205)

        first = self.receiver.poll()

        self.assertEqual(
            first["measurement_sequence"],
            205,
        )

        self.now = 2000

        self.emit(65535)
        self.assertIsNone(self.receiver.poll())

        self.emit(205)
        self.assertIsNone(self.receiver.poll())

        self.now = 3000

        self.emit(206)

        measurement = self.receiver.poll()

        self.assertEqual(
            measurement["measurement_sequence"],
            206,
        )

        self.assertEqual(measurement["received_ms"], 3000)
        self.assertEqual(first["received_ms"], 1000)

        stats = self.receiver.get_stats()

        self.assertEqual(stats["unavailable_sequences"], 1)
        self.assertEqual(stats["duplicate_measurements"], 1)
        self.assertEqual(stats["new_measurements"], 2)
        self.assertEqual(stats["decoded_packets"], 4)

    def test_restart_after_scan_start_failure(self):
        self.ble.fail_scan = True

        with self.assertRaises(RuntimeError):
            self.receiver.start()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())

        self.ble.fail_scan = False

        self.receiver.start()

        self.assertTrue(self.receiver.is_running())
        self.assertTrue(self.ble.active())

        self.emit(205)

        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            205,
        )

        stats = self.receiver.get_stats()

        self.assertEqual(stats["scan_errors"], 0)
        self.assertEqual(stats["new_measurements"], 1)

    def test_restart_after_unexpected_scan_termination(self):
        self.receiver.start()

        self.emit(205)
        self.receiver.poll()

        self.emit(206)

        self.ble.finish_scan()

        self.assertFalse(self.receiver.is_running())

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

        self.receiver.stop()
        self.receiver.start()

        self.assertTrue(self.receiver.is_running())

        stats = self.receiver.get_stats()

        self.assertEqual(stats["queue_depth"], 0)
        self.assertEqual(stats["scan_errors"], 0)
        self.assertEqual(stats["new_measurements"], 0)

        self.emit(205)

        self.assertEqual(
            self.receiver.poll()["measurement_sequence"],
            205,
        )


class FaultInjectingBLE(FakeBLE):
    """Bluetooth simulator with controllable lifecycle failures."""

    def __init__(self):
        super().__init__()

        self.fail_stop = False
        self.fail_deactivation = False
        self.refuse_deactivation = False
        self.fail_irq_detach = False
        self.irq_detach_attempts = 0

    def irq(self, handler):
        if handler is None:
            self.irq_detach_attempts += 1

            if self.fail_irq_detach:
                raise RuntimeError(
                    "Simulated IRQ detach failure"
                )

        return super().irq(handler)

    def active(self, value=None):
        if value is False:
            if self.fail_deactivation:
                raise RuntimeError(
                    "Simulated deactivation failure"
                )

            if self.refuse_deactivation:
                return self.enabled

        return super().active(value)

    def gap_scan(self, *args):
        if args[0] is None and self.fail_stop:
            self.scan_calls.append(args)

            raise RuntimeError(
                "Simulated scan stop failure"
            )

        return super().gap_scan(*args)


class TestBLEReceiverLifecycleFailures(unittest.TestCase):
    """Verify cleanup, error accounting and recovery."""

    def setUp(self):
        self.ble = FaultInjectingBLE()

        self.receiver = BLEReceiver(
            target_mac=TARGET_MAC,
            ble=self.ble,
            clock=lambda: 1000,
        )

        self.addCleanup(self.cleanup_receiver)

    def cleanup_receiver(self):
        self.ble.fail_scan = False
        self.ble.fail_stop = False
        self.ble.fail_deactivation = False
        self.ble.refuse_deactivation = False

        self.receiver.stop()

    def test_scan_stop_failure_is_counted(self):
        self.receiver.start()

        self.ble.fail_stop = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated scan stop failure$",
        ):
            self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertFalse(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

        before = self.receiver.get_stats()

        self.receiver.stop()

        self.assertEqual(
            self.receiver.get_stats(),
            before,
        )

    def test_deactivation_failure_allows_retry(self):
        self.receiver.start()

        self.ble.fail_deactivation = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated deactivation failure$",
        ):
            self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertTrue(self.ble.active())
        self.assertTrue(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

        self.ble.fail_deactivation = False

        self.receiver.stop()

        self.assertFalse(self.ble.active())
        self.assertFalse(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

    def test_deactivation_refusal_is_detected(self):
        self.receiver.start()

        self.ble.refuse_deactivation = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Bluetooth deactivation failed$",
        ):
            self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertTrue(self.ble.active())
        self.assertTrue(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

        self.ble.refuse_deactivation = False

        self.receiver.stop()

        self.assertFalse(self.ble.active())
        self.assertFalse(self.receiver._owns_ble)

    def test_both_shutdown_failures_are_counted(self):
        self.receiver.start()

        self.ble.fail_stop = True
        self.ble.fail_deactivation = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated deactivation failure$",
        ):
            self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertTrue(self.ble.active())
        self.assertTrue(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            2,
        )

        self.ble.fail_stop = False
        self.ble.fail_deactivation = False

        self.receiver.stop()

        self.assertFalse(self.ble.active())
        self.assertFalse(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            2,
        )

    def test_startup_error_survives_scan_stop_failure(self):
        self.ble.fail_scan = True
        self.ble.fail_stop = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated scan failure$",
        ):
            self.receiver.start()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertFalse(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            2,
        )

        self.ble.fail_scan = False
        self.ble.fail_stop = False

        self.receiver.start()

        self.assertTrue(self.receiver.is_running())
        self.assertTrue(self.ble.active())

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            0,
        )

    def test_startup_error_survives_deactivation_failure(self):
        self.ble.fail_scan = True
        self.ble.fail_deactivation = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated scan failure$",
        ):
            self.receiver.start()

        self.assertFalse(self.receiver.is_running())
        self.assertTrue(self.ble.active())
        self.assertTrue(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            2,
        )

        self.ble.fail_scan = False
        self.ble.fail_deactivation = False

        self.receiver.start()

        self.assertTrue(self.receiver.is_running())
        self.assertTrue(self.ble.active())

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            0,
        )

        self.ble.emit(
            TARGET_MAC,
            make_advertisement(205),
        )

        measurement = self.receiver.poll()

        self.assertIsNotNone(measurement)

        self.assertEqual(
            measurement["measurement_sequence"],
            205,
        )


class TestBLEReceiverIRQResources(unittest.TestCase):
    """Verify IRQ handler ownership and resource release."""

    def setUp(self):
        self.ble = FaultInjectingBLE()

        self.receiver = BLEReceiver(
            target_mac=TARGET_MAC,
            ble=self.ble,
            clock=lambda: 1000,
        )

        self.addCleanup(self.cleanup_receiver)

    def cleanup_receiver(self):
        self.ble.fail_scan = False
        self.ble.fail_stop = False
        self.ble.fail_deactivation = False
        self.ble.refuse_deactivation = False
        self.ble.fail_irq_detach = False

        self.receiver.stop()

    def test_irq_detached_after_shutdown(self):
        self.receiver.start()

        self.assertIsNotNone(self.ble.handler)

        self.receiver.stop()

        self.assertIsNone(self.ble.handler)
        self.assertFalse(self.ble.active())
        self.assertFalse(self.receiver._owns_ble)
        self.assertEqual(self.ble.irq_detach_attempts, 1)

        self.receiver.stop()

        self.assertEqual(self.ble.irq_detach_attempts, 1)

    def test_irq_restored_after_restart(self):
        self.receiver.start()
        self.receiver.stop()

        self.assertIsNone(self.ble.handler)

        self.receiver.start()

        self.assertIsNotNone(self.ble.handler)

        self.ble.emit(
            TARGET_MAC,
            make_advertisement(205),
        )

        measurement = self.receiver.poll()

        self.assertIsNotNone(measurement)

        self.assertEqual(
            measurement["measurement_sequence"],
            205,
        )

        self.receiver.stop()

        self.assertIsNone(self.ble.handler)
        self.assertEqual(self.ble.irq_detach_attempts, 2)

    def test_irq_detach_failure_allows_retry(self):
        self.receiver.start()

        self.ble.fail_irq_detach = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated IRQ detach failure$",
        ):
            self.receiver.stop()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertTrue(self.receiver._owns_ble)
        self.assertIsNotNone(self.ble.handler)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

        self.ble.fail_irq_detach = False

        self.receiver.stop()

        self.assertIsNone(self.ble.handler)
        self.assertFalse(self.receiver._owns_ble)
        self.assertEqual(self.ble.irq_detach_attempts, 2)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            1,
        )

    def test_startup_error_survives_irq_detach_failure(self):
        self.ble.fail_scan = True
        self.ble.fail_irq_detach = True

        with self.assertRaisesRegex(
            RuntimeError,
            "^Simulated scan failure$",
        ):
            self.receiver.start()

        self.assertFalse(self.receiver.is_running())
        self.assertFalse(self.ble.active())
        self.assertTrue(self.receiver._owns_ble)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            2,
        )

        self.ble.fail_scan = False
        self.ble.fail_irq_detach = False

        self.receiver.start()

        self.assertTrue(self.receiver.is_running())
        self.assertIsNotNone(self.ble.handler)

        self.assertEqual(
            self.receiver.get_stats()["scan_errors"],
            0,
        )

    def test_external_irq_handler_is_preserved(self):
        def external_handler(event, data):
            pass

        self.ble.active(True)
        self.ble.irq(external_handler)

        try:
            with self.assertRaises(RuntimeError):
                self.receiver.start()

            self.receiver.stop()

            self.assertTrue(self.ble.active())
            self.assertIs(self.ble.handler, external_handler)
            self.assertEqual(self.ble.irq_detach_attempts, 0)

        finally:
            self.ble.active(False)
            self.ble.irq(None)

    def test_pending_packets_survive_irq_detach(self):
        self.receiver.start()

        self.ble.emit(
            TARGET_MAC,
            make_advertisement(205),
        )

        self.ble.emit(
            TARGET_MAC,
            make_advertisement(206),
        )

        self.receiver.stop()

        self.assertIsNone(self.ble.handler)
        self.assertFalse(self.ble.active())

        self.assertEqual(
            self.receiver.get_stats()["queue_depth"],
            2,
        )

        first = self.receiver.poll()
        second = self.receiver.poll()

        self.assertIsNotNone(first)
        self.assertIsNotNone(second)

        self.assertEqual(first["measurement_sequence"], 205)
        self.assertEqual(second["measurement_sequence"], 206)

        self.assertIsNone(self.receiver.poll())

        self.assertEqual(
            self.receiver.get_stats()["queue_depth"],
            0,
        )

        self.assertEqual(
            self.receiver.get_stats()["new_measurements"],
            2,
        )


if __name__ == "__main__":
    unittest.main()
