"""Installiert mAIndory unter Debian: ComfyUI, die Bildmodelle, die Seite und ein Symbol im Startmenü.

python3 install.py              Fragt nach Ordner und Modellen.
python3 install.py --help       Zeigt alle Schalter.

Kann jederzeit erneut gestartet werden: Vorhandenes bleibt, abgebrochene Downloads gehen weiter, die Seite wird aktualisiert.
"""
import argparse
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "app"))
from start import Problem, entry, folder, write

GB = 2**30
# The same versions as in the Windows package
COMFY = "https://github.com/Comfy-Org/ComfyUI/archive/refs/tags/v0.50.0.tar.gz"
COMFY_HASH = "3f47061e4759c1efd249630ac9ce3228ab32eb3f18475ed115edc795c26a2e66"  # of requirements.txt; GitHub may pack the archive anew
TORCH = ["torch==2.14.1", "torchvision==0.29.1", "torchaudio==2.11.0", "--index-url", "https://download.pytorch.org/whl/cu130"]
PROGRAM = 12 * GB
OWN = {"entpackt", "venv", "mAIndory.ini"}  # left by an interrupted run


def windows_list():
    """Models with size and checksum, read from the Windows installer, so there is only one list."""
    text = (HERE / "Install-mAIndory.ps1").read_text(encoding="utf-8-sig")
    known = {}

    def full(url):
        return re.sub(r"\$(\w+)", lambda x: known[x[1]], url)
    for name, url in re.findall(r"""(?m)^\$(\w+) = ["']((?:https:|\$hf)[^"']+)["']""", text):
        known[name] = full(url)
    models = [{"sets": re.findall(r"\w+", sets), "path": path.replace("\\", "/"), "size": int(size), "url": full(url), "hash": digest}
              for sets, path, size, url, digest in re.findall(r"""@\{ Set = (.+?); Path = '(.+?)'; Size = (\d+); Url = "(.+?)"; Hash = '(\w{64})' \}""", text)]
    size, digest, url = re.search(r"\$preview = @\{ Size = (\d+); Hash = '(\w{64})'\s+Url = '(.+?)' \}", text).groups()
    extensions = re.findall(r"@\{ Folder = '(.+?)'; Url = '(.+?)'; Proof = '(.+?)'; Hash = '(\w{64})' \}", text)
    return re.search(r"(?m)^\$version = '([\d.]+)'", text)[1], models, {"size": int(size), "hash": digest, "url": url}, extensions


def step(text):
    print(f"\n\033[36m{text}\033[0m")


def yes(question):
    return input(f"{question} (j/n) ").strip().lower().startswith(("j", "y"))


def digest_of(path):
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def download(file, path):
    """Downloads to <file>.part, continues an interrupted download and only accepts the expected content."""
    part = path.with_name(path.name + ".part")
    path.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        for attempt in range(6):
            have = part.stat().st_size if part.exists() else 0
            if have >= file["size"]:
                break
            try:
                with urllib.request.urlopen(urllib.request.Request(file["url"], headers={"Range": f"bytes={have}-", "User-Agent": "mAIndory"}), timeout=60) as answer:
                    with open(part, "ab" if answer.status == 206 else "wb") as out:
                        while piece := answer.read(1 << 20):
                            out.write(piece)
                            if sys.stdout.isatty():
                                print(f"\r  {out.tell() / file['size']:4.0%}", end="", flush=True)
            except OSError as err:
                if attempt == 5:
                    raise Problem(f"Download abgebrochen ({err}): {file['url']}\nInstaller einfach noch einmal starten, er macht an dieser Stelle weiter.") from None
        print("\r  Prüfsumme wird geprüft ...")
        if digest_of(part) == file["hash"]:
            part.rename(path)
            return
        part.unlink()
        print("  Die Datei war beschädigt und wird noch einmal geladen.")
    raise Problem(f"Die Prüfsumme stimmt nicht: {file['url']}")


def unpack(url, target, proof, wanted):
    """Unpacks an archive of GitHub, which holds one folder, into target. proof: a file in it with this checksum."""
    shutil.rmtree(target, ignore_errors=True)
    raw = target.with_name(target.name + ".neu")
    shutil.rmtree(raw, ignore_errors=True)
    raw.mkdir(parents=True)
    with urllib.request.urlopen(url, timeout=60) as answer, tarfile.open(fileobj=answer, mode="r|gz") as archive:
        archive.extractall(raw, filter="data")
    inside, = raw.iterdir()
    if digest_of(inside / proof) != wanted:
        raise Problem(f"Unerwarteter Inhalt: {url}")
    inside.rename(target)
    raw.rmdir()


def absolute(text, what):
    path = Path(text).expanduser()
    if not path.is_absolute() or path == Path("/"):
        raise Problem(f"Bitte für {what} einen vollständigen Ordner angeben, zum Beispiel /home/ich/mAIndory (nicht „{text}“).")
    return Path(os.path.normpath(path))


def existing(path):
    return next(x for x in (path, *path.parents) if x.exists())


def check_computer():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout
        name, memory, driver = out.splitlines()[0].split(", ")
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        raise Problem("Keine NVIDIA-Grafikkarte gefunden, oder ihr Treiber fehlt. mAIndory braucht eine mit mindestens 8 GB Speicher.\nDer Treiber muss 580 oder neuer sein, siehe README, Abschnitt Debian.") from None
    print(f"  {name}, {round(int(memory) / 1024)} GB, Treiber {driver}")
    if int(driver.split(".")[0]) < 580:
        raise Problem(f"Der NVIDIA-Treiber {driver} ist zu alt, nötig ist 580 oder neuer. Debian selbst liefert oft einen älteren, siehe README, Abschnitt Debian.")
    if int(memory) < 7500:
        print("  Achtung: Die Grafikkarte hat weniger als 8 GB Speicher. Bilder dauern sehr lange oder schlagen fehl.")
    if os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") < 30 * GB:
        print("  Achtung: Weniger als 32 GB Arbeitsspeicher. Das Laden der Modelle kann lange dauern oder fehlschlagen.")
    if not shutil.which("gio"):
        print("  Achtung: Ohne das Programm gio lassen sich Dateien nicht in den Papierkorb legen. Nachholen mit: sudo apt install libglib2.0-bin")


def desktop_entry(target):
    def quoted(path):
        return '"' + re.sub(r'(["`$\\])', r"\\\1", str(path)).replace("\\", "\\\\").replace("%", "%%") + '"'
    text = f"""[Desktop Entry]
Type=Application
Name=mAIndory
Comment=Bilder erstellen und bearbeiten
Exec={quoted(target / 'venv/bin/python')} {quoted(target / 'start.py')}
Icon={target / 'ComfyUI/custom_nodes/mAIndory/web/icon-512.png'}
Terminal=true
Categories=Graphics;
"""
    places = [Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "applications"]
    if shutil.which("xdg-user-dir"):
        desktop = Path(subprocess.run(["xdg-user-dir", "DESKTOP"], capture_output=True, text=True).stdout.strip() or Path.home())
        if desktop != Path.home() and desktop.is_dir():
            places.append(desktop)
    for place in places:
        place.mkdir(parents=True, exist_ok=True)
        (place / "mAIndory.desktop").write_text(text, encoding="utf-8")
        (place / "mAIndory.desktop").chmod(0o755)


def install(wish):
    version, models, preview, extensions = windows_list()
    print(f"\033[32mmAIndory {version} - Installation\033[0m")
    if os.name == "nt":
        raise Problem("Unter Windows bitte Install.cmd starten.")
    if os.geteuid() == 0:
        raise Problem("Bitte ohne sudo starten, sonst gehören die Bilder später root.")
    if sys.version_info < (3, 11):
        raise Problem("Nötig ist Python 3.11 oder neuer, also Debian 12 oder 13.")
    if not importlib.util.find_spec("ensurepip"):
        raise Problem("Es fehlt ein Paket. Bitte zuerst ausführen: sudo apt install python3-venv")
    default = Path.home() / "mAIndory"
    target = absolute(wish.target or (not wish.yes and input(f"Installationsordner (Eingabetaste = {default}): ").strip()) or str(default), "die Installation")
    if re.search("OneDrive|Nextcloud|Dropbox", str(target)):
        raise Problem("Bitte keinen Cloud-Ordner nehmen, sonst werden die großen Modelle hochgeladen.")
    comfy = target / "ComfyUI"
    ready = (comfy / "main.py").exists() and (target / "venv/bin/python").exists()
    inside = {x.name for x in target.iterdir()} if target.exists() else set()
    if not ready and inside - OWN - {"entpackt.neu"}:
        raise Problem(f"Der Ordner {target} ist nicht leer. Nimm bitte einen neuen oder leeren Ordner.")
    # Paths given now go into mAIndory.ini, otherwise what is already there counts
    root = absolute(wish.modelle, "--modelle") if wish.modelle else folder(target, "Modelle", comfy / "models")
    pictures = absolute(wish.bilder, "--bilder") if wish.bilder else folder(target, "Bilder", target / "Bilder")

    step("1. Rechner prüfen")
    check_computer()
    if not wish.yes:
        print("\nKrea 2 wird immer installiert (Bilder aus Text und aus Fotos). Zusätzlich möglich:")
        wish.kreaint8 = wish.kreaint8 or yes("  Krea 2 Turbo INT8, genauere Fassung von Krea 2, 12,6 GB?")
        wish.zimage = wish.zimage or yes("  Z-Image-Turbo, nur aus Text, 10 GB?")
        wish.chroma = wish.chroma or yes("  Chroma1-HD, nur aus Text, langsamer, 14 GB?")
        wish.sdxl = wish.sdxl or yes("  SDXL 1.0, älter, viele LoRAs, 6,5 GB?")
        wish.extras = wish.extras or yes("  Fotos schärfen, Stellen im Bild suchen, Körperhaltung übernehmen, 7,4 GB?")
        wish.chat = wish.chat or yes("  Chat und Bilder beschreiben mit Gemma 4, 7,5 GB?")
    sets = {"Krea"} | {name for name in ("KreaInt8", "ZImage", "Chroma", "SDXL", "Extras", "Chat") if getattr(wish, name.lower())}
    todo = [x for x in models if sets & {*x["sets"]} and not any((place / x["path"]).exists() for place in (root, comfy / "models"))]
    # What each drive needs; the models may lie on another one
    need = {}
    for path, size in ((target, GB if ready else PROGRAM), (root, sum(x["size"] for x in todo))):
        place = existing(path)
        need.setdefault(place.stat().st_dev, [place, 0])[1] += size
    print(f"\n  Ordner:    {target}\n  Modelle:   {root}\n  Bilder:    {pictures}\n  Download:  {(sum(x['size'] for x in todo) + (0 if ready else 4 * GB)) / GB:.1f} GB")
    for place, size in need.values():
        free = shutil.disk_usage(place).free
        print(f"  Platz bei {place}: {size / GB:.1f} GB nötig, {free / GB:.1f} GB frei")
        if free < size:
            raise Problem(f"Bei {place} ist zu wenig Platz.")
    print("\n  Die Modelle haben eigene Lizenzen, Krea 2 und Identity Edit mit Einschränkungen. Links stehen in der README.")
    if not wish.yes and not yes("Lizenzen beachten und Installation starten?"):
        return print("Abgebrochen, nichts wurde geändert.")
    target.mkdir(parents=True, exist_ok=True)
    # Now, so an interrupted installation remembers the folders. The ZIP of GitHub unpacks into mAIndory-<branch>; an entry that is already there stays
    branch = {} if (target / "mAIndory.ini").exists() else {"Branch": "dev" if HERE.name.startswith("mAIndory-dev") else "main"}
    write(target, {"Modelle": root, "Bilder": pictures, **branch})

    step("2. ComfyUI")
    python = target / "venv/bin/python"
    if ready:
        print("  Schon vorhanden, bleibt unverändert.")
    else:
        fresh = target / "entpackt"
        unpack(COMFY, fresh, "requirements.txt", COMFY_HASH)
        subprocess.run([sys.executable, "-m", "venv", target / "venv"], check=True)
        # /tmp often lies in the memory and is too small for these packages
        temp = fresh / "temp-pip"
        temp.mkdir()
        for packages in (TORCH, ["-r", fresh / "requirements.txt"]):
            print("  PyTorch wird geladen, etwa 3 GB, das dauert ..." if packages is TORCH else "  Weitere Pakete werden geladen ...")
            if subprocess.run([python, "-m", "pip", "install", "--no-cache-dir", "--disable-pip-version-check", "--quiet", "--progress-bar", "on", *packages], env={**os.environ, "TMPDIR": str(temp)}).returncode:
                raise Problem("Die Python-Pakete ließen sich nicht installieren, siehe Meldungen oben. Den Installer kannst du einfach noch einmal starten.")
        shutil.rmtree(temp)
        fresh.rename(comfy)  # last: only then the installation counts as complete

    step("3. Erweiterungen für Krea 2")
    nodes = comfy / "custom_nodes"
    for name, url, proof, digest in extensions:
        if (nodes / name).exists():
            print(f"  {name}: schon vorhanden.")
        else:
            unpack(url + ".tar.gz", nodes / name, proof, digest)

    step("4. Bildmodelle")
    if not todo:
        print("  Alle schon vorhanden.")
    for i, file in enumerate(todo, 1):
        print(f"  {i} von {len(todo)}: {Path(file['path']).name} ({file['size'] / GB:.1f} GB)")
        download(file, root / file["path"])
    small = root / "vae_approx/lighttaew2_1.safetensors"
    if not small.exists():
        print("  Vorschaumodell")
        raw = target / "vorschau.safetensors"
        download(preview, raw)
        small.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([python, "-I", HERE / "app/preview-model.py", raw, small], check=True)
        raw.unlink()

    step("5. mAIndory")
    page = nodes / "mAIndory"
    (page / "web").mkdir(parents=True, exist_ok=True)
    for source, goal in (*((x, page) for x in (HERE / "app/mAIndory").glob("*.py")), *((x, page / "web") for x in (HERE / "app/mAIndory/web").iterdir()),
                         (HERE / "app/start.py", target), (HERE / "app/LoRA umwandeln.sh", target)):
        shutil.copy(source, goal)
    if not wish.no_shortcut:
        desktop_entry(target)
    print("\n\033[32mFertig.\033[0m")
    print("Start: " + (f"{python} {target / 'start.py'}" if wish.no_shortcut else "„mAIndory“ im Startmenü.") + " Das erste Bild dauert länger, weil die Modelle geladen werden.")
    print(f"Die Ordner für Bilder und Modelle stehen in {target / 'mAIndory.ini'} und lassen sich dort ändern.")
    if ready:
        print("Lief mAIndory gerade, dann schließe das Textfenster und starte es neu.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("target", nargs="?", help="Installationsordner, zum Beispiel ~/mAIndory")
    parser.add_argument("--modelle", help="eigener Ordner für die Bildmodelle")
    parser.add_argument("--bilder", help="eigener Ordner für die fertigen Bilder")
    parser.add_argument("--kreaint8", action="store_true", help="zusätzlich Krea 2 Turbo INT8, die genauere Fassung von Krea 2 (12,6 GB)")
    parser.add_argument("--zimage", action="store_true", help="zusätzlich Z-Image-Turbo (10 GB)")
    parser.add_argument("--chroma", action="store_true", help="zusätzlich Chroma1-HD (14 GB)")
    parser.add_argument("--sdxl", action="store_true", help="zusätzlich SDXL 1.0 (6,5 GB)")
    parser.add_argument("--extras", action="store_true", help="zusätzlich Fotos schärfen, Stellen suchen, Körperhaltung (7,4 GB)")
    parser.add_argument("--chat", action="store_true", help="zusätzlich Gemma 4 für den Chat und zum Beschreiben von Bildern (7,5 GB)")
    parser.add_argument("--yes", action="store_true", help="nicht nachfragen")
    parser.add_argument("--no-shortcut", action="store_true", help="kein Symbol anlegen")
    try:
        install(parser.parse_args())
    except (Problem, OSError, subprocess.SubprocessError, tarfile.TarError) as err:
        sys.exit(f"\n\033[31mFehler: {err}\033[0m")
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nAbgebrochen. Beim nächsten Start geht es an dieser Stelle weiter.")
