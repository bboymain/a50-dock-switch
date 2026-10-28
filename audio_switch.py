import json
import os
import subprocess
import sys
import threading

DIR = os.path.dirname(os.path.abspath(__file__))
HELPER_EXE = os.path.join(DIR, "helper.exe")
TEMP_HELPER_EXE = os.path.join(DIR, "helper.new.exe")
_compile_lock = threading.Lock()


def _compile_helper():
    with _compile_lock:
        src_path = os.path.join(DIR, "helper.cs")
        if getattr(sys, "frozen", False) and os.path.exists(HELPER_EXE):
            return
        if os.path.exists(HELPER_EXE) and os.path.getmtime(HELPER_EXE) >= os.path.getmtime(src_path):
            return
        ps = (
            "Add-Type -TypeDefinition (Get-Content -Raw '%s') "
            "-OutputAssembly '%s' -OutputType ConsoleApplication" % (src_path, TEMP_HELPER_EXE)
        )
        kwargs = {}
        if sys.platform == "win32":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        r = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
            capture_output=True, text=True, **kwargs
        )
        if r.returncode != 0 or not os.path.exists(TEMP_HELPER_EXE):
            if os.path.exists(TEMP_HELPER_EXE):
                os.remove(TEMP_HELPER_EXE)
            raise RuntimeError("helper compile failed: " + r.stdout + r.stderr)
        os.replace(TEMP_HELPER_EXE, HELPER_EXE)


def _run(args):
    _compile_helper()
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
    r = subprocess.run([HELPER_EXE] + args, capture_output=True, text=True,
                       timeout=15, **kwargs)
    if r.returncode != 0:
        raise RuntimeError("helper error: " + (r.stderr or r.stdout).strip())
    return r.stdout


def list_devices():
    """Returns list of dicts: {id, name, is_default}."""
    out = _run(["list"])
    devices = []
    for line in out.splitlines():
        parts = line.split("\t", 2)
        if len(parts) != 3:
            continue
        devices.append({
            "is_default": parts[0] == "1",
            "id": parts[1],
            "name": parts[2],
        })
    return devices


def set_default(device_id):
    _run(["set", device_id])


def connect(device_name):
    return _run(["connect", device_name]).strip()


def get_default_id():
    return _run(["getdefault"]).strip()


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "set":
        set_default(sys.argv[2])
    elif len(sys.argv) > 2 and sys.argv[1] == "connect":
        print(connect(sys.argv[2]))
    elif len(sys.argv) > 1 and sys.argv[1] == "getdefault":
        print(get_default_id())
    else:
        for d in list_devices():
            mark = "*" if d["is_default"] else " "
            print("%s %s  %s" % (mark, d["name"], d["id"]))
