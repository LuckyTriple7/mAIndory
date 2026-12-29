"""Starts and ends mAIndory, also when it hangs: a small page on port 8189 and an icon next to the clock (tray.ps1). Windows only."""
import http.client
import json
import os
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import psutil  # ComfyUI brings it along

HERE = Path(__file__).resolve().parent
HOME = HERE.parent
PORT, PAGE = 8189, 8188  # PAGE as in start.ps1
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
    """Any answer counts. Not the page itself: asking for it keeps mAIndory from ending after the last window."""
    connection = http.client.HTTPConnection("127.0.0.1", PAGE, timeout=3)
    try:
        connection.request("GET", "/mAIndory/vault?job")
        return "locked" if connection.getresponse().status == 423 else "running"
    except (OSError, http.client.HTTPException):
        return ""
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


def look():
    global state
    programs, windows = find()
    state = watch.judge(ask(), programs[0].pid if programs else 0, bool(windows), time.monotonic())


def keep_looking():
    while True:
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
            subprocess.Popen([*POWERSHELL, str(HOME / "start.ps1"), "-NoPage"], cwd=HOME, creationflags=subprocess.CREATE_NEW_CONSOLE)
        look()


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

    def tell(self):
        now = state
        self.answer(200, json.dumps({"state": now, "text": TEXTS[now]}, ensure_ascii=False).encode())

    # Only the last part of the path counts, so a proxy can offer the helper under /helfer/
    def do_GET(self):
        name = self.path.partition("?")[0].rpartition("/")[2]
        if name == "status":
            self.tell()
        elif not name:
            self.answer(200, (HERE / "index.html").read_bytes(), "text/html")
        else:
            self.answer(404, b"{}")

    def do_POST(self):
        # Other websites must not press the buttons. Browsers always send Origin here, the icon does not.
        # Plain http only counts for this PC: any name could point to it, but nobody else gets a certificate for one of ours
        origin = self.headers.get("Origin")
        if origin is not None and origin not in (f"https://{self.headers.get('Host')}", f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"):
            return self.answer(403, b"{}")
        name = self.path.rpartition("/")[2]
        if name not in ("start", "stop"):
            return self.answer(404, b"{}")
        act(name)
        self.tell()


class Server(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows a second helper could otherwise open the same port
    daemon_threads = True


def tray():
    while subprocess.run([*POWERSHELL, str(HERE / "tray.ps1"), "-Port", str(PORT)], creationflags=subprocess.CREATE_NO_WINDOW).returncode:
        time.sleep(10)  # it crashed; the page goes on meanwhile
    os._exit(0)  # ended in its menu


if __name__ == "__main__":
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        raise SystemExit  # already running
    threading.Thread(target=keep_looking, daemon=True).start()
    threading.Thread(target=tray, daemon=True).start()
    server.serve_forever()
