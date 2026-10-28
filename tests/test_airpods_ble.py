import unittest

from airpods_ble import decode_battery


class AirPodsBatteryTests(unittest.TestCase):
    def test_decodes_case_buds_and_charging_flags(self):
        payload = bytes([0x07, 0x19, 0x01, 0x0E, 0x20, 0x62,
                         0xA7, 0xB3, 0x09, 0x02, 0x04])
        self.assertEqual(decode_battery(payload), {
            "case": (30, False), "left": (100, True), "right": (70, True)
        })

    def test_maps_battery_nibbles_from_right_sending_bud(self):
        payload = bytes([0x07, 0x19, 0x01, 0x0E, 0x20, 0x42,
                         0xA7, 0xB3, 0x09, 0x02, 0x04])
        self.assertEqual(decode_battery(payload), {
            "case": (30, False), "left": (70, True), "right": (100, True)
        })

    def test_unknown_levels_and_incomplete_messages(self):
        payload = bytes([0x07, 0x19, 0x01, 0x0E, 0x20, 0x62,
                         0xF7, 0xAF, 0x09, 0x02, 0x04])
        self.assertEqual(decode_battery(payload), {
            "case": None, "left": None, "right": (70, True)
        })
        self.assertIsNone(decode_battery(payload[:7]))
        self.assertIsNone(decode_battery(bytes([0x07, 0x12, 0x01]) + payload[3:]))
        self.assertIsNone(decode_battery(payload[:3] + bytes([0x19, 0x20]) + payload[5:]))


if __name__ == "__main__":
    unittest.main()
