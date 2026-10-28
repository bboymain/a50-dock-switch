import sys
import types
import unittest
from unittest.mock import Mock, patch

import main


def device(device_id, name, is_default=False):
    return {"id": device_id, "name": name, "is_default": is_default}


class AirPodsRoutingTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "paused": False,
            "docked_id": "speakers",
            "docked_name": "Speakers",
            "undocked_id": "a50",
            "undocked_name": "Astro A50",
            "volumes": {},
        }

    def test_connect_routes_once_and_remembers_the_previous_default(self):
        airpods = device("airpods", main.AIRPODS_OUTPUT)
        devices = [device("speakers", "Speakers", True), airpods]
        volume_ctrl = types.ModuleType("volume_ctrl")
        volume_ctrl.apply_remembered = Mock()

        with patch.object(main.audio_switch, "set_default") as set_default, \
             patch.object(main.cfg, "log"), \
             patch.dict(sys.modules, {"volume_ctrl": volume_ctrl}):
            selected, connected, restore = main.update_airpods_route(
                devices, "off", self.data, False, None)
            self.assertEqual((selected, connected, restore),
                             (airpods, True, ("speakers", "Speakers")))
            set_default.assert_called_once_with("airpods")
            volume_ctrl.apply_remembered.assert_called_once_with("airpods", {})

            devices = [device("speakers", "Speakers"),
                       device("airpods", main.AIRPODS_OUTPUT, True)]
            main.update_airpods_route(devices, "off", self.data, connected, restore)
            set_default.assert_called_once_with("airpods")

    def test_disconnect_restores_previous_active_output(self):
        devices = [device("monitor", "Monitor", True),
                   device("speakers", "Speakers")]
        volume_ctrl = types.ModuleType("volume_ctrl")
        volume_ctrl.apply_remembered = Mock()

        with patch.object(main.audio_switch, "set_default") as set_default, \
             patch.object(main.cfg, "log"), \
             patch.dict(sys.modules, {"volume_ctrl": volume_ctrl}):
            selected, connected, restore = main.update_airpods_route(
                devices, "off", self.data, True, ("speakers", "Speakers"))

        self.assertIsNone(selected)
        self.assertFalse(connected)
        self.assertIsNone(restore)
        set_default.assert_called_once_with("speakers")

    def test_disconnect_falls_back_to_current_a50_state(self):
        devices = [device("monitor", "Monitor", True)]
        selected, connected, restore, route = main.airpods_route(
            devices, "undocked", self.data, True, ("removed", "Removed"))
        self.assertIsNone(selected)
        self.assertFalse(connected)
        self.assertIsNone(restore)
        self.assertEqual(route, ("a50", "Astro A50"))

    def test_case_routes_to_current_a50_target_even_if_airpods_endpoint_remains(self):
        devices = [device("airpods", main.AIRPODS_OUTPUT, True),
                   device("speakers", "Speakers")]
        volume_ctrl = types.ModuleType("volume_ctrl")
        volume_ctrl.apply_remembered = Mock()

        with patch.object(main.audio_switch, "set_default") as set_default, \
             patch.object(main.cfg, "log"), \
             patch.dict(sys.modules, {"volume_ctrl": volume_ctrl}):
            selected, connected, restore = main.update_airpods_route(
                devices, "docked", self.data, True,
                ("monitor", "Monitor"), wearing=False)

        self.assertIsNone(selected)
        self.assertFalse(connected)
        self.assertIsNone(restore)
        set_default.assert_called_once_with("speakers")
        volume_ctrl.apply_remembered.assert_called_once_with("speakers", {})


if __name__ == "__main__":
    unittest.main()
