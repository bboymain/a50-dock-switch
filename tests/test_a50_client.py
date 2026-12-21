import unittest
from unittest.mock import patch

import a50_client


def reply(status, payload):
    body = bytes([2, status, len(payload)]) + bytes(payload)
    return list(body.ljust(64, b"\x00"))


# Frames recorded from a real A50 Gen 3 base station.
STATUS_CHARGING = reply(2, bytes.fromhex("02010100020202000203800002048b00"))
STATUS_UNDOCKED = reply(2, bytes.fromhex("020100000202010002033f0002040b00"))
NO_SLAVE = reply(1, b"\x05\x00\x00\x01HID_ERROR_SLAVE_NO_SLAVE\x00")


class FakeBase:
    """Answers each command with its list of frames, delivered in order."""

    def __init__(self, answers):
        self.answers = answers
        self.pending = []
        self.written = []

    def open_path(self, path):
        self.pending = []

    def write(self, frame):
        self.written.append(bytes(frame))
        self.pending = list(self.answers.get(frame[1], []))
        return len(frame)

    def read(self, length, timeout):
        return self.pending.pop(0) if self.pending else []

    def close(self):
        pass


class Gen3Tests(unittest.TestCase):
    def client(self, answers):
        self.base = FakeBase(answers)
        for name, value in (("device", lambda: self.base),
                            ("enumerate", lambda *a: [{"path": b"p", "product_id": 0x15}])):
            p = patch.object(a50_client.hid, name, value)
            p.start()
            self.addCleanup(p.stop)
        client = a50_client.open_client()
        self.assertEqual(client.generation, 3)
        return client

    def test_docked_and_charging(self):
        client = self.client({0x54: [reply(2, [3])], 0x72: [STATUS_CHARGING]})
        snap = client.getSnapshot()
        self.assertEqual(snap["headset"], {"isDocked": True, "isOn": True})
        self.assertEqual(snap["battery"], {"isCharging": True, "chargePercent": 11})
        self.assertEqual(client.getActiveEqPreset(), 2)

    def test_undocked_status_block(self):
        client = self.client({0x54: [reply(2, [2])], 0x72: [STATUS_UNDOCKED]})
        snap = client.getSnapshot()
        self.assertEqual(snap["headset"], {"isDocked": False, "isOn": True})
        self.assertEqual(snap["battery"], {"isCharging": False, "chargePercent": 11})
        self.assertEqual(client.getBalance(), 0x3F)

    def test_headset_off_still_reports_dock_state(self):
        client = self.client({0x54: [reply(2, [0])], 0x72: [NO_SLAVE]})
        snap = client.getSnapshot()
        self.assertEqual(snap["headset"], {"isDocked": False, "isOn": False})
        self.assertIsNone(snap["battery"])

    def test_skips_replies_to_other_commands(self):
        client = self.client({0x68: [reply(2, [3]), reply(2, [0x68, 4, 74, 74]),
                                     reply(2, [0x68, 5, 20, 20])]})
        self.assertEqual(client._query(0x68, [5])[2], 20)
        self.assertEqual(self.base.written[0][:4], bytes([2, 0x68, 1, 5]))
        self.assertEqual(len(self.base.written[0]), 64)


class DetectionTests(unittest.TestCase):
    def test_other_products_use_the_gen4_client(self):
        with patch.object(a50_client.hid, "enumerate", lambda *a: [{"product_id": 0x2C}]):
            self.assertEqual(a50_client.open_client().generation, 4)

    def test_missing_base_station(self):
        with patch.object(a50_client.hid, "enumerate", lambda *a: []):
            with self.assertRaisesRegex(RuntimeError, "HID interface not found"):
                a50_client.open_client()


if __name__ == "__main__":
    unittest.main()
