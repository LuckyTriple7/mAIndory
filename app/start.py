"""Opens mAIndory on Linux; starts ComfyUI first if it is not running. The same as start.ps1 on Windows.

python start.py [...]     Anything added goes on to ComfyUI, for example --lowvram.
"""
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

HOME = Path(__file__).resolve().parent
URL = "http://127.0.0.1:8188/extensions/mAIndory/index.html"
BROWSERS = "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "microsoft-edge-stable", "brave-browser"
KINDS = "background_removal", "checkpoints", "diffusion_models", "loras", "text_encoders", "upscale_models", "vae", "vae_approx"
TEMPLATE = """; Folders of mAIndory. Change them in mAIndory with the gear at the top right or here: change the path after the =, save, restart mAIndory.

; The finished pictures go here.
Bilder=

; The models are here. Subfolders: background_removal, checkpoints, diffusion_models,
; loras, text_encoders, upscale_models, vae and vae_approx. So LoRAs belong in .../loras.
Modelle=

; Optional: address of your own SkySend server, to share pictures encrypted with a link,
; for example https://share.example.com. Empty means off.
SkySend=

; Where new versions of mAIndory come from: main (stable) or dev (the latest, less tested).
Branch=main
"""


class Problem(Exception):
    """Carries a text for people."""


# mAIndory.ini, read and written as in schutz.py
def entry(home, name):
    ini = home / "mAIndory.ini"
    found = re.findall(rf"(?mi)^[ \t]*{name}[ \t]*=[ \t]*(\S.*)$", ini.read_text(encoding="utf-8-sig")) if ini.exists() else []
    return found[-1].strip().strip('"') if found else ""


def folder(home, name, default):
    path = os.path.expandvars(entry(home, name) or str(default))
    if not re.match("/.", path):
        raise Problem(f"mAIndory.ini: {name} needs a complete folder, for example /home/me/mAIndory/{name} (not {path})")
    return Path(path)


def write(home, values):
    ini = home / "mAIndory.ini"
    text = ini.read_text(encoding="utf-8-sig") if ini.exists() else TEMPLATE
    for name, value in values.items():
        text, found = re.subn(rf"(?mi)^[ \t]*{name}[ \t]*=.*$", lambda _: f"{name}={value}", text)
        if not found:
            text = f"{text.rstrip()}\n{name}={value}\n"
    ini.write_text(text, encoding="utf-8-sig")


def running():
    try:
        with urllib.request.urlopen(URL, timeout=3) as answer:
            return answer.status == 200
    except OSError:
        return False


def open_page():
    """A window of its own without tabs and address bar; without one of these browsers the default one decides."""
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return print(f"Open this address in the browser: {URL}")
    browser = next(filter(None, map(shutil.which, BROWSERS)), None)
    if not browser:
        return webbrowser.open(URL)
    # In a session of its own, so it outlives this window
    subprocess.Popen([browser, f"--app={URL}", "--start-maximized"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def prepare():
    """Reads the settings; returns what ComfyUI needs to know."""
    models = HOME / "ComfyUI" / "models"
    pictures, chosen = folder(HOME, "Bilder", HOME / "Bilder"), folder(HOME, "Modelle", models)
    pictures.mkdir(parents=True, exist_ok=True)
    if not chosen.is_dir():
        raise Problem(f"The models folder from mAIndory.ini is missing: {chosen}")
    # Optional, so a wrong address must not keep mAIndory from starting
    share, branch = entry(HOME, "SkySend").rstrip("/"), entry(HOME, "Branch").lower()
    if share and not re.fullmatch(r'https://[^\s"/?#]+(/[^\s"?#]*)?', share):
        print(f"mAIndory.ini: SkySend needs an address with https:// (not {share}). Sharing is off.")
        share = ""
    env = {**os.environ, "MAINDORY_SKYSEND": share, "MAINDORY_BRANCH": "dev" if branch == "dev" else "main"}
    args = ["--output-directory", pictures]
    if chosen != models:
        # ComfyUI reads further model folders from such a file; its own folder stays in use
        yaml, path = HOME / "modellordner.yaml", str(chosen).replace("'", "''")
        yaml.write_text(f"mAIndory:\n  base_path: '{path}'\n" + "".join(f"  {x}: {x}\n" for x in KINDS), encoding="utf-8")
        args += ["--extra-model-paths-config", yaml]
    if entry(HOME, "Turbo").lower() in ("an", "ein", "ja"):  # as in start.ps1
        args += ["--fast", "diffusion_graphs"]
    args += ["--cache-ram", "3", "6"]  # as in start.ps1
    return args, env


def main():
    if running():
        return open_page()
    print("mAIndory is starting, please wait about half a minute ...\nKeep this window open. It closes by itself as soon as you close mAIndory.")
    opened = False
    while True:
        args, env = prepare()  # also after a restart from the page, which may have changed them
        program = subprocess.Popen([HOME / "venv/bin/python", "-s", "ComfyUI/main.py", "--disable-auto-launch", "--offline", "--listen", "127.0.0.1", "--port", "8188", *args, *sys.argv[1:]], cwd=HOME, env=env)
        end = time.monotonic() + 300
        while not running():
            if program.poll() is not None or time.monotonic() > end:
                program.kill()
                raise Problem("The start failed, see the messages above.")
            time.sleep(1)
        print("Ready.")
        if not opened:
            open_page()
            opened = True
        code = program.wait()
        if code == 75:  # from mAIndory/__init__.py; the page is still open and works again after the restart
            print("mAIndory has crashed, mostly because the memory of the graphics card was not enough. It is restarting now ...")
        elif code == 76:  # the restart button of the page
            print("mAIndory is restarting ...")
        elif code:
            raise Problem("mAIndory ended unexpectedly, see the messages above.")
        else:
            return


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (Problem, OSError) as err:
        print(f"\n{err}")
        if sys.stdin.isatty():
            input("Press Enter to close")  # otherwise the window would close together with the message
        sys.exit(1)
