"""The helper with the real start.ps1 and a stand-in for ComfyUI, in a folder and on ports of its own. Called by test.py."""
import ctypes
import http.client
import json
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

from nachbau import APP

SOURCE = APP.parent
sys.path.insert(0, str(SOURCE / "helfer"))
import helfer

PROGRAM = '''
import os, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        while os.path.exists("haengt"):
            time.sleep(.1)
        if os.path.exists("neustart"):
            os.remove("neustart")
            os._exit(76)
        self.send_response(423 if os.path.exists("gesperrt") and "index" not in self.path else 200)
        self.end_headers()
        if self.path == "/api/queue":  # two pages, one of them with another job on the side, and one program that says nothing
            self.wfile.write(b'{"queue_running": [[1, "a", {}, {"client_id": "x", "mAIndory_left": 12}, []]], "queue_pending": [[2, "b", {}, {"client_id": "x", "mAIndory_left": 12}, []], [3, "c", {}, {"client_id": "y", "mAIndory_left": 2}, []], [4, "d", {}, {}, []]]}')
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[sys.argv.index("--port") + 1])), Handler).serve_forever()
'''


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def ask(method, path, **headers):
    connection = http.client.HTTPConnection("127.0.0.1", helfer.PORT, timeout=60)
    connection.request(method, path, headers=headers)
    answer = connection.getresponse()
    return answer.status, answer.read()


def until(wanted, seconds=60):
    end = time.monotonic() + seconds
    while True:
        helfer.look()
        now = json.loads(ask("GET", "/helfer/status")[1])["state"]
        if now == wanted:
            return
        assert time.monotonic() < end, (now, wanted)
        time.sleep(.3)


def shown(window):
    """Whether the console of this start.ps1 can be seen."""
    user, at, owner = ctypes.windll.user32, None, ctypes.c_ulong()
    user.FindWindowExW.restype, user.FindWindowExW.argtypes = ctypes.c_void_p, [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p]
    while at := user.FindWindowExW(None, at, "ConsoleWindowClass", "mAIndory program (keep open)"):
        user.GetWindowThreadProcessId(ctypes.c_void_p(at), ctypes.byref(owner))
        if owner.value == window.pid:
            return bool(user.IsWindowVisible(ctypes.c_void_p(at)))
    raise AssertionError("no text window")


def check():
    w = helfer.Watch()
    for now, answer, program, window, state in [
            (0, "", 0, False, "off"), (1, "", 0, True, "starting"), (5, "", 7, True, "starting"), (184, "", 7, True, "starting"), (186, "", 7, True, "hanging"),
            (190, "locked", 7, True, "locked"), (200, "running", 7, True, "running"), (229, "", 7, True, "running"), (231, "", 7, True, "hanging"), (232, "running", 7, True, "running"),
            (240, "", 8, True, "starting"), (250, "", 0, True, "starting"), (266, "", 0, True, "failed"), (270, "", 0, False, "off")]:
        assert w.judge(answer, program, window, now) == state, (now, state)

    folder = Path(tempfile.mkdtemp(prefix="mAIndory test-")).resolve()
    helfer.HOME, helfer.PORT, helfer.PAGE = folder, free_port(), free_port()
    server = helfer.Server(("127.0.0.1", helfer.PORT), helfer.Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        try:
            helfer.Server(("127.0.0.1", helfer.PORT), helfer.Handler)
        except OSError:
            pass
        else:
            assert False, "a second helper on the same port"

        web = folder / "ComfyUI/custom_nodes/mAIndory/web"
        web.mkdir(parents=True)
        (web / "index.html").write_text("x")
        (web / "icon-192.png").write_bytes(b"icon")
        shutil.copytree(SOURCE / "helfer", folder / "helfer")
        (folder / "ComfyUI/main.py").write_text(PROGRAM)
        (folder / "python_embeded").mkdir()
        # The small python.exe of a virtual environment needs only this file to find the real one
        shutil.copy(Path(__import__("venv").__file__).parent / "scripts/nt/venvlauncher.exe", folder / "python_embeded/python.exe")
        (folder / "python_embeded/pyvenv.cfg").write_text(f"home = {sys.base_prefix}\n")
        shutil.copy(SOURCE / "einstellungen.ps1", folder)
        start = (SOURCE / "start.ps1").read_text(encoding="ascii")
        assert "127.0.0.1:8188/" in start and "--port 8188 " in start
        (folder / "start.ps1").write_text(start.replace("8188", str(helfer.PAGE)), encoding="ascii")

        here = f"127.0.0.1:{helfer.PORT}"
        status, page = ask("GET", "/helfer/")
        assert status == 200 and b"mAIndory Helfer" in page and ask("GET", "/helfer/helfer.py")[0] == ask("GET", "/helfer/..%2FmAIndory.ini")[0] == 404 and ask("GET", "/start")[0] == 404
        assert ask("GET", "/helfer/icon-192.png") == (200, b"icon") and json.loads(ask("GET", "/helfer/manifest.json")[1])["start_url"] == "/helfer/"
        for bad in ("https://example.com", "null", "http://example.com"):  # the last one with a name that points to this PC
            assert ask("POST", "/start", Origin=bad, Host="example.com:8189")[0] == 403, bad
        until("off")
        assert not any(helfer.find())

        assert ask("POST", "/start", Origin="http://" + here)[0] == 200
        assert ask("POST", "/start")[0] == 200  # pressed twice
        until("running")
        info = json.loads(ask("GET", "/helfer/status?info")[1])["info"]
        assert 0 < info["ram"][0] < info["ram"][1] and info["disks"] and 0 <= info["cpu"] <= 100 and info["standby"] >= 0 and 0 < info["runs"] < info["up"] and info["orders"] == 15, info
        assert "info" not in json.loads(ask("GET", "/status")[1]), "the icon asks all the time and must not wake the graphics card"

        # The standby button, with a stand-in for powercfg: the real one would change this PC
        real, times = helfer.run, [5400, 1800]
        def run(*command):
            if command[0] != "powercfg":
                return real(*command)
            if command[1] == "/change":
                assert command[2] == "standby-timeout-ac"
                times[0] = int(command[3]) * 60
            return "Maximum: 0xffffffff\n" + "".join(f"Index: 0x{x:08x}\n" for x in times)
        helfer.run = run
        try:
            assert ask("POST", "/helfer/awake", Origin="https://example.com")[0] == 403 and times == [5400, 1800]
            for action, wanted in ("awake", 0), ("awake", 0), ("sleep", 5400), ("sleep", 5400):  # twice: pressed in two windows
                info = json.loads(ask("POST", "/helfer/" + action, Origin="http://" + here)[1])["info"]
                assert times == [wanted, 1800] and (info["sleep"], info["before"]) == (wanted, 5400), (action, times, info)
        finally:
            helfer.run = real
        programs, windows = helfer.find()
        assert len(programs) == len(windows) == 1 and not shown(windows[0]), "it runs hidden"
        # The restart button: another program and another start.ps1, hidden again
        (folder / "neustart").touch()
        end = time.monotonic() + 30
        while (folder / "neustart").exists() or helfer.find()[0] in ([], programs) or len(helfer.find()[1]) != 1:
            helfer.ask()
            assert time.monotonic() < end, helfer.find()
            time.sleep(.3)
        programs, windows = helfer.find()
        assert not shown(windows[0])
        (folder / "gesperrt").touch()
        until("locked")
        (folder / "haengt").touch()
        status, body = ask("POST", "/helfer/stop", Origin="https://maindory.example.com", Host="maindory.example.com")
        assert status == 200 and json.loads(body)["state"] == "off", body
        assert not any(helfer.find()) and not windows[0].is_running()

        # A start that fails waits for a key in its window; the next start clears it away
        (folder / "mAIndory.ini").write_text("Modelle=C:\\gibt es nicht\n", encoding="utf-8-sig")
        ask("POST", "/start")
        until("failed")
        assert shown(helfer.find()[1][0]), "the reason must be seen"
        (folder / "haengt").unlink()
        (folder / "mAIndory.ini").unlink()
        ask("POST", "/start")
        until("locked")
        assert len(helfer.find()[1]) == 1

        # Started again after a crash, not after its menu or beside another one, and the reason is written down
        real, helfer.LOG, waited = (subprocess.run, time.sleep), folder / "helfer.log", []
        try:
            time.sleep = waited.append
            for codes, said in (([0xC0000005, 0], ["startet.", "Unerwartet beendet, Code 0xc0000005", "startet.", "Am Symbol"]), ([3], ["startet.", "schon"])):
                helfer.LOG.unlink(missing_ok=True)
                left = list(codes)
                subprocess.run = lambda *_, **__: subprocess.CompletedProcess([], left.pop(0))
                helfer.guard()
                lines = helfer.LOG.read_text(encoding="utf-8").splitlines()
                assert not left and len(lines) == len(said) and all(x in y for x, y in zip(said, lines)), lines
            assert waited == [10]
        finally:
            subprocess.run, time.sleep = real
    finally:
        helfer.end()
        server.shutdown()
        shutil.rmtree(folder, ignore_errors=True)


if __name__ == "__main__":
    check()
    print("ok")
