"""Starts and ends mAIndory, also when it hangs: a small page on port 8189 and an icon next to the clock (tray.ps1). Windows only."""
import faulthandler
import http.client
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psutil  # ComfyUI brings it along

HERE = Path(__file__).resolve().parent
HOME = HERE.parent
LOG = HERE / "helfer.log"  # when it started and ended, and why; not offered on the page
PORT, PAGE = 8189, 8188  # PAGE as in start.ps1
WEB = "ComfyUI/custom_nodes/mAIndory/web"  # the icons of mAIndory, also there while it is off
FILES = {"": ("helfer/index.html", "text/html"), "manifest.json": ("helfer/manifest.json", "application/manifest+json"), **{x: (f"{WEB}/{x}", "image/png") for x in ("icon-192.png", "icon-512.png")}}
POWERSHELL = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
TEXTS = {"off": "mAIndory ist aus.", "starting": "mAIndory startet ...", "running": "mAIndory läuft.", "locked": "mAIndory läuft und wartet auf das Passwort.",
         "hanging": "mAIndory antwortet nicht.", "failed": "Der Start ist fehlgeschlagen oder mAIndory ist abgestürzt. Der Grund steht im Textfenster auf dem Rechner."}


def same(path, other):
    return os.path.normcase(path) == os.path.normcase(other)


def find():
    """The running ComfyUI of this folder and the text windows with its start.ps1."""
    programs, windows = [], []
    for p in psutil.process_iter(["name"]):
        try:
            name = (p.info["name"] or "").lower()
            if name == "python.exe" and same(p.exe(), HOME / "python_embeded/python.exe") and any(same(x, r"ComfyUI\main.py") for x in p.cmdline()):
                programs.append(p)
            elif name == "powershell.exe":
                line = p.cmdline()
                if any(option.lower() == "-file" and same(script, HOME / "start.ps1") for option, script in zip(line, line[1:])):
                    windows.append(p)
        except psutil.Error:
            pass  # ended meanwhile, or of another user
    return programs, windows


def ask():
    """The state, "" without an answer, and how many pictures are being made or wait. Not the page itself: asking for it keeps mAIndory from ending after the last window."""
    connection = http.client.HTTPConnection("127.0.0.1", PAGE, timeout=3)
    try:
        connection.request("GET", "/api/queue")
        answer = connection.getresponse()
        if answer.status == 423:
            return "locked", None
        try:
            queue, pages = json.loads(answer.read()), {}
            for job in queue["queue_running"] + queue["queue_pending"]:
                # A page sends one picture at a time and says how many it still has to make
                page = job[3].get("client_id") or job[1]
                pages[page] = max(pages.get(page, 1), int(job[3].get("mAIndory_left", 1)))
            return "running", sum(pages.values())
        except (ValueError, KeyError, TypeError, IndexError, AttributeError):
            return "running", None
    except (OSError, http.client.HTTPException):
        return "", None
    finally:
        connection.close()


class Watch:
    """Tells the state. While models are loaded mAIndory may be silent for a moment, so it only counts as hanging after a while."""
    seen, since, good = None, 0., ""

    def judge(self, answer, program, window, now):
        if (program, window) != self.seen:
            self.seen, self.since, self.good = (program, window), now, ""
        if answer:
            self.since, self.good = now, answer
            return answer
        if not program and not window:
            return "off"
        if now - self.since < (30 if self.good else 180 if program else 15):
            return self.good or "starting"
        return "hanging" if program else "failed"


watch, one_at_a_time, state = Watch(), threading.Lock(), "off"
orders, started = None, None  # of the running mAIndory


def look():
    global state, orders, started
    answer, orders = ask()  # first, so a program that answers is found below
    programs, windows = find()
    state = watch.judge(answer, programs[0].pid if programs else 0, bool(windows), time.monotonic())
    try:
        started = programs[0].create_time() if programs else None
    except psutil.Error:
        started = None


def files():
    return [(HERE / x).stat().st_mtime for x in ("helfer.py", "tray.ps1")]


def keep_looking():
    mine = files()
    while True:
        if files() != mine:
            note("Ein Update hat den Helfer ersetzt.")
            os._exit(1)  # guard() starts the new one
        with one_at_a_time:
            look()
        time.sleep(3)


def end():
    programs, windows = find()
    # The window first, otherwise it reports an unexpected end and waits for a key. Its children stay: the browser may be one of them
    doomed = windows + programs
    for p in programs:
        try:
            doomed += p.children(recursive=True)
        except psutil.Error:
            pass
    for p in doomed:
        try:
            p.kill()
        except psutil.Error:
            pass
    psutil.wait_procs(doomed, timeout=10)


def act(action):
    with one_at_a_time:
        look()
        if action == "stop":
            end()
        elif state in ("off", "failed"):
            end()  # the window of a failed start
            subprocess.Popen(["conhost.exe", *POWERSHELL, str(HOME / "start.ps1"), "-NoPage", "-Hidden"], cwd=HOME, startupinfo=subprocess.STARTUPINFO(dwFlags=subprocess.STARTF_USESHOWWINDOW, wShowWindow=subprocess.SW_HIDE))
        look()


def run(*command):
    """What a program of Windows prints, "" if it fails."""
    try:
        return subprocess.run(command, capture_output=True, timeout=5, check=True, creationflags=subprocess.CREATE_NO_WINDOW).stdout.decode("ascii", "ignore")
    except (OSError, subprocess.SubprocessError):
        return ""


def limits():
    """Seconds until standby, plugged in and on battery: the last two numbers, the words around them depend on the language."""
    return [int(x, 16) for x in re.findall(r"0x[0-9a-f]{8}", run("powercfg", "/q", "SCHEME_CURRENT", "SUB_SLEEP", "STANDBYIDLE"))[-2:]]


def before():
    """Seconds until standby before the button switched it off."""
    try:
        return int((HOME / "helfer/standby.txt").read_text())
    except (OSError, ValueError):
        return 7200


def rest(action):
    """Switches the standby while plugged in off or on again. The one on battery stays, it saves the battery."""
    global measured
    with measuring:
        now = limits()
        if action == "awake" and now and now[0]:
            (HOME / "helfer/standby.txt").write_text(str(now[0]))
            run("powercfg", "/change", "standby-timeout-ac", "0")
        elif action == "sleep" and now and not now[0]:
            run("powercfg", "/change", "standby-timeout-ac", str(max(1, before() // 60)))
        measured = float("-inf"), {}


def computer():
    """How the computer is doing; bytes, percent, degrees and seconds. What it cannot tell is left out."""
    ram, power = psutil.virtual_memory(), psutil.sensors_battery()
    found = {"name": socket.gethostname(), "cpu": psutil.cpu_percent(.3), "ram": [ram.total - ram.available, ram.total], "up": time.time() - psutil.boot_time(), "disks": []}
    for disk in psutil.disk_partitions():
        if "fixed" in disk.opts:
            try:
                space = psutil.disk_usage(disk.mountpoint)
                found["disks"].append([disk.device[:2], space.free, space.total])
            except OSError:
                pass  # locked by BitLocker
    if power:
        found["battery"], found["plugged"] = power.percent, power.power_plugged
    sleep = limits()
    if len(sleep) == 2:
        found["standby"], found["sleep"], found["before"] = sleep[bool(power) and not power.power_plugged], sleep[0], before()
    try:
        used, memory, total, heat = run("nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu", "--format=csv,noheader,nounits").splitlines()[0].split(",")
        found["gpu"], found["vram"] = float(used), [float(memory) * 2**20, float(total) * 2**20]
        found["heat"] = float(heat)  # last: some cards answer "[N/A]"
    except (ValueError, IndexError):
        pass
    return found


measuring, measured = threading.Lock(), (float("-inf"), {})


def info():
    """Only measured while someone looks at the page, so the graphics card can sleep, and once for all windows."""
    global measured
    with measuring:
        if time.monotonic() - measured[0] > 2:
            measured = time.monotonic(), computer()
        return {**measured[1], "orders": orders, "runs": started and time.time() - started}


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def log_message(self, *_):
        pass  # pythonw has no place for it

    def answer(self, status, body, kind="application/json"):
        self.send_response(status)
        for name, value in {"Content-Type": kind + "; charset=utf-8", "Content-Length": len(body), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Content-Security-Policy": "frame-ancestors 'none'"}.items():
            self.send_header(name, str(value))
        self.end_headers()
        self.wfile.write(body)

    def tell(self, more=None):
        now = state
        self.answer(200, json.dumps({"state": now, "text": TEXTS[now], **(more or {})}, ensure_ascii=False).encode())

    # Only the last part of the path counts, so a proxy can offer the helper under /helfer/
    def do_GET(self):
        path, _, query = self.path.partition("?")
        name = path.rpartition("/")[2]
        if name == "status":
            self.tell({"info": info()} if query == "info" else None)
        elif name in FILES and (HOME / FILES[name][0]).is_file():
            self.answer(200, (HOME / FILES[name][0]).read_bytes(), FILES[name][1])
        else:
            self.answer(404, b"{}")

    def do_POST(self):
        # Other websites must not press the buttons. Browsers always send Origin here, the icon does not.
        # Plain http only counts for this PC: any name could point to it, but nobody else gets a certificate for one of ours
        origin = self.headers.get("Origin")
        if origin is not None and origin not in (f"https://{self.headers.get('Host')}", f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
            return self.answer(403, b"{}")
        name = self.path.rpartition("/")[2]
        if name in ("awake", "sleep"):
            rest(name)
            return self.tell({"info": info()})
        if name not in ("start", "stop"):
            return self.answer(404, b"{}")
        act(name)
        self.tell()


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows a second helper could otherwise open the same port
    daemon_threads = True

    def handle_error(self, *_):
        if not isinstance(sys.exc_info()[1], OSError):  # a browser that went away is no error
            traceback.print_exc()


def tray():
    while subprocess.run([*POWERSHELL, str(HERE / "tray.ps1"), "-Port", str(PORT), "-Owner", str(os.getpid())], creationflags=subprocess.CREATE_NO_WINDOW).returncode:
        time.sleep(10)  # it crashed; the page goes on meanwhile
    os._exit(0)  # ended in its menu


def note(text):
    with LOG.open("a", encoding="utf-8") as file:
        file.write(f"{time.strftime('%d.%m.%Y %H:%M:%S')}  {text}\n")


def guard():
    """Runs the helper itself as a second program and starts it again if it ends in any other way than in the menu of its icon."""
    while True:
        if LOG.exists() and LOG.stat().st_size > 200_000:
            LOG.write_bytes(LOG.read_bytes()[-100_000:])
        note("Der Helfer startet.")
        code = subprocess.run([sys.executable, "-I", str(HERE / "helfer.py"), "run"]).returncode
        if code in (0, RUNS_ALREADY):
            return note("Er läuft schon, dieser zweite endet." if code else "Am Symbol neben der Uhr beendet.")
        note(f"Unerwartet beendet, Code {code:#x}. In 10 Sekunden startet er neu.")
        time.sleep(10)  # its old icon goes meanwhile


def crash(what):
    """Without one of its threads the helper would go on with an old state, so it ends and is started again."""
    traceback.print_exception(what.exc_type, what.exc_value, what.exc_traceback)
    os._exit(1)


RUNS_ALREADY = 3


if __name__ == "__main__":
    if sys.argv[1:] != ["run"]:
        guard()
        raise SystemExit
    sys.stderr = LOG.open("a", encoding="utf-8", buffering=1)  # pythonw has none
    faulthandler.enable()
    threading.excepthook = crash
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        raise SystemExit(RUNS_ALREADY)
    threading.Thread(target=keep_looking, daemon=True).start()
    threading.Thread(target=tray, daemon=True).start()
    server.serve_forever()
