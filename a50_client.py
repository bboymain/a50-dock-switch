"""Picks the right HID client for the connected Astro A50 base station.

Gen 4 is handled by hyperheadset. Gen 3 (9886:0015) speaks almost the same
protocol, with these differences (observed on real hardware):

- 0x7C (battery) and 0x6C / 0x67 (get / set active EQ preset) are rejected
  with HID_ERROR_UNHANDLED_PACKET.
- 0x72 returns a status block instead of just the balance: four entries of
  [0x02, id, value, 0x00], see STATUS_* below.
- 0x6A returns raw noise gate parameters, not a mode number.
- 0x72 fails with HID_ERROR_SLAVE_NO_SLAVE while the headset is off.
"""
import time

import hid
from hyperheadset import AstroA50Client, BatteryStatus

VENDOR_ID = 0x9886
GEN3_PRODUCT_ID = 0x0015

REPORT_ID = 0x02
REPORT_LENGTH = 64
RESPONSE_ERROR = 0x01
RESPONSE_OK = 0x02

CMD_HEADSET_STATUS = 0x54
CMD_STATUS_BLOCK = 0x72

# id 1 is an on/off toggle driven by a headset button; the app has no use for it.
STATUS_EQ_PRESET = 2
STATUS_BALANCE = 3
STATUS_BATTERY = 4


class Gen4Client(AstroA50Client):
    generation = 4


class Gen3Client(AstroA50Client):
    generation = 3

    def _findDevicePath(self):
        for device in hid.enumerate(VENDOR_ID, GEN3_PRODUCT_ID):
            return device["path"]
        raise RuntimeError("Astro A50 HID interface not found (base station unplugged?).")

    @staticmethod
    def _matches(command, request, payload):
        # Other programs' replies reach every open handle, so check that this
        # one answers our question.
        if command == CMD_HEADSET_STATUS:
            return len(payload) == 1
        if command == CMD_STATUS_BLOCK:
            return len(payload) == 16 and payload[0] == 0x02
        expected = [command] + list(request[:1])
        return list(payload[:len(expected)]) == expected

    def _exchange(self, path, command, request):
        """Returns (payload, error); both are None when nothing useful came back."""
        frame = [REPORT_ID, command, len(request)] + [b & 0xFF for b in request]
        frame += [0] * (REPORT_LENGTH - len(frame))
        device = hid.device()
        try:
            device.open_path(path)
            if device.write(bytes(frame)) < 0:
                return None, "write failed"
            deadline = time.monotonic() + 0.25
            while True:
                left = int((deadline - time.monotonic()) * 1000)
                if left <= 0:
                    return None, None
                reply = bytes(device.read(REPORT_LENGTH, left))
                if len(reply) < 3 or reply[0] != REPORT_ID:
                    continue
                payload = reply[3:3 + reply[2]]
                if reply[1] == RESPONSE_ERROR:
                    text = payload[4:].split(b"\x00")[0]
                    return None, text.decode("ascii", errors="replace")
                if reply[1] == RESPONSE_OK and self._matches(command, request, payload):
                    return payload, None
        finally:
            device.close()

    def _query(self, commandId, payloadBytes=None, retries=4):
        command = int(commandId)
        request = list(payloadBytes or [])
        path = self._findDevicePath()
        error = None
        for attempt in range(retries):
            if attempt:
                time.sleep(0.06)
            try:
                payload, reason = self._exchange(path, command, request)
            except OSError as e:
                payload, reason = None, str(e)
            if payload is not None:
                return payload
            error = reason or error
        raise RuntimeError("No valid response for cmd 0x%02X%s" % (
            command, " (%s)" % error if error else ""))

    def _status(self):
        block = self._query(CMD_STATUS_BLOCK)
        return {block[i + 1]: block[i + 2] for i in range(0, len(block), 4)}

    def getBatteryStatus(self, retries=1):
        value = self._status()[STATUS_BATTERY]
        return BatteryStatus(isCharging=bool(value & 0x80), chargePercent=value & 0x7F)

    def getActiveEqPreset(self):
        return self._status()[STATUS_EQ_PRESET]

    def getBalance(self):
        return self._status()[STATUS_BALANCE]

    def getSnapshot(self, battery=True, headset=True, sidetone=False, includeTimestamp=True):
        # The battery is unreadable while the headset is off, which must not
        # hide the dock state.
        snapshot = super().getSnapshot(False, headset, sidetone, includeTimestamp)
        if battery:
            try:
                status = self.getBatteryStatus()
            except RuntimeError:
                snapshot["battery"] = None
            else:
                snapshot["battery"] = {
                    "isCharging": status.isCharging,
                    "chargePercent": status.chargePercent,
                }
        return snapshot


def open_client():
    products = {d["product_id"] for d in hid.enumerate(VENDOR_ID, 0)}
    if not products:
        raise RuntimeError("Astro A50 HID interface not found (driver should be 'USB Input Device').")
    return Gen3Client() if GEN3_PRODUCT_ID in products else Gen4Client()
