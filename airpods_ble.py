import asyncio
import threading
import time


APPLE_COMPANY_ID = 0x004C
AIRPODS_PRO_MODELS = {0x0E20, 0x1420, 0x2420}
MIN_RSSI = -70
# shortcut: BLE addresses rotate, so nearby same-model AirPods can match; bind a stable identity if Windows exposes one.


def watch(on_worn, on_state, log):
    lock = threading.Lock()
    last_attempt = float("-inf")
    last_seen = 0
    wearing_now = None
    last_error = None

    def detected(_device, advertisement):
        nonlocal last_attempt, last_seen, wearing_now
        payload = advertisement.manufacturer_data.get(APPLE_COMPANY_ID, b"")
        if len(payload) < 6 or payload[0] != 0x07 or payload[2] != 0x01:
            return
        model = int.from_bytes(payload[3:5], "big")
        if model not in AIRPODS_PRO_MODELS:
            return

        wearing = bool(payload[5] & 0x0A)
        now = time.monotonic()
        if advertisement.rssi < MIN_RSSI:
            return
        with lock:
            last_seen = now
            changed = wearing != wearing_now
            wearing_now = wearing
            reconnect = wearing and now - last_attempt >= 30
            if reconnect:
                last_attempt = now
        if changed:
            on_state(wearing)
        if reconnect:
            threading.Thread(target=on_worn, daemon=True).start()

    async def scan():
        nonlocal wearing_now
        from bleak import BleakScanner

        async with BleakScanner(detection_callback=detected):
            log("AirPods BLE wear watcher active")
            while True:
                await asyncio.sleep(2)
                with lock:
                    expired = wearing_now and time.monotonic() - last_seen > 15
                    if expired:
                        wearing_now = False
                if expired:
                    on_state(False)

    while True:
        try:
            asyncio.run(scan())
            last_error = None
        except Exception as exc:
            with lock:
                was_wearing = wearing_now
                wearing_now = False
                last_seen = 0
            if was_wearing:
                on_state(False)
            message = str(exc)
            if message != last_error:
                log("AirPods Bluetooth scan failed: " + message)
                last_error = message
            time.sleep(10)
