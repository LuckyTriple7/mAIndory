"""Installs mAIndory on Debian: ComfyUI, the image models, the page and an icon in the start menu.

python3 install.py              Asks for the folder and the models.
python3 install.py --help       Shows all options.

Can be started again at any time: what is there stays, interrupted downloads continue, the page is updated.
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
    return input(f"{question} (y/n) ").strip().lower().startswith(("j", "y"))  # j: ja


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
                    raise Problem(f"Download interrupted ({err}): {file['url']}\nJust start the installer again, it continues from here.") from None
        print("\r  Verifying the checksum ...")
        if digest_of(part) == file["hash"]:
            part.rename(path)
            return
        part.unlink()
        print("  The file was damaged and is downloaded again.")
    raise Problem(f"The checksum does not match: {file['url']}")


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
        raise Problem(f"Unexpected content: {url}")
    inside.rename(target)
    raw.rmdir()


def absolute(text, what):
    path = Path(text).expanduser()
    if not path.is_absolute() or path == Path("/"):
        raise Problem(f"Please enter a complete folder for {what}, for example /home/me/mAIndory (not “{text}”).")
    return Path(os.path.normpath(path))


def existing(path):
    return next(x for x in (path, *path.parents) if x.exists())


def check_computer():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader,nounits"], capture_output=True, text=True, check=True).stdout
        name, memory, driver = out.splitlines()[0].split(", ")
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        raise Problem("No NVIDIA graphics card found, or its driver is missing. mAIndory needs one with at least 8 GB of memory.\nThe driver must be 580 or newer, see the Debian section of the README.") from None
    print(f"  {name}, {round(int(memory) / 1024)} GB, driver {driver}")
    if int(driver.split(".")[0]) < 580:
        raise Problem(f"The NVIDIA driver {driver} is too old, 580 or newer is needed. Debian itself often has an older one, see the Debian section of the README.")
    if int(memory) < 7500:
        print("  Warning: The graphics card has less than 8 GB of memory. Pictures take very long or fail.")
    if os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") < 30 * GB:
        print("  Warning: Less than 32 GB of RAM. Loading the models can take long or fail.")
    if not shutil.which("gio"):
        print("  Warning: Without the program gio, files cannot be moved to the trash. Install it with: sudo apt install libglib2.0-bin")


def desktop_entry(target):
    def quoted(path):
        return '"' + re.sub(r'(["`$\\])', r"\\\1", str(path)).replace("\\", "\\\\").replace("%", "%%") + '"'
    text = f"""[Desktop Entry]
Type=Application
Name=mAIndory
Comment=Create and edit pictures
Comment[de]=Bilder erstellen und bearbeiten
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
        raise Problem("On Windows, please start Install.cmd.")
    if os.geteuid() == 0:
        raise Problem("Please start it without sudo, otherwise the pictures will belong to root.")
    if sys.version_info < (3, 11):
        raise Problem("Python 3.11 or newer is needed, so Debian 12 or 13.")
    if not importlib.util.find_spec("ensurepip"):
        raise Problem("A package is missing. Please run this first: sudo apt install python3-venv")
    default = Path.home() / "mAIndory"
    target = absolute(wish.target or (not wish.yes and input(f"Installation folder (Enter = {default}): ").strip()) or str(default), "the installation")
    if re.search("OneDrive|Nextcloud|Dropbox", str(target)):
        raise Problem("Please do not use a cloud folder, otherwise the large models are uploaded.")
    comfy = target / "ComfyUI"
    ready = (comfy / "main.py").exists() and (target / "venv/bin/python").exists()
    inside = {x.name for x in target.iterdir()} if target.exists() else set()
    if not ready and inside - OWN - {"entpackt.neu"}:
        raise Problem(f"The folder {target} is not empty. Please use a new or empty folder.")
    # Paths given now go into mAIndory.ini, otherwise what is already there counts
    root = absolute(wish.modelle, "--modelle") if wish.modelle else folder(target, "Modelle", comfy / "models")
    pictures = absolute(wish.bilder, "--bilder") if wish.bilder else folder(target, "Bilder", target / "Bilder")

    step("1. Checking the computer")
    check_computer()
    if not wish.yes:
        print("\nKrea 2 is always installed (pictures from text and from photos). You can add:")
        wish.kreaint8 = wish.kreaint8 or yes("  Krea 2 Turbo INT8, a more precise version of Krea 2, 12.6 GB?")
        wish.zimage = wish.zimage or yes("  Z-Image-Turbo, from text only, 10 GB?")
        wish.chroma = wish.chroma or yes("  Chroma1-HD, from text only, slower, 14 GB?")
        wish.sdxl = wish.sdxl or yes("  SDXL 1.0, older, many LoRAs, 6.5 GB?")
        wish.extras = wish.extras or yes("  Sharpen photos, find things in a picture, copy poses, detect AI pictures, 8.2 GB?")
        wish.chat = wish.chat or yes("  Chat and describe pictures with Gemma 4, 7.5 GB?")
        wish.video = wish.video or yes("  Short videos from your pictures or from text with Wan 2.2, about 2 to 12 minutes each, 18.1 GB?")
    sets = {"Krea"} | {name for name in ("KreaInt8", "ZImage", "Chroma", "SDXL", "Extras", "Chat", "Video") if getattr(wish, name.lower())}
    todo = [x for x in models if sets & {*x["sets"]} and not any((place / x["path"]).exists() for place in (root, comfy / "models"))]
    # What each drive needs; the models may lie on another one
    need = {}
    for path, size in ((target, GB if ready else PROGRAM), (root, sum(x["size"] for x in todo))):
        place = existing(path)
        need.setdefault(place.stat().st_dev, [place, 0])[1] += size
    print(f"\n  Folder:    {target}\n  Models:    {root}\n  Pictures:  {pictures}\n  Download:  {(sum(x['size'] for x in todo) + (0 if ready else 4 * GB)) / GB:.1f} GB")
    for place, size in need.values():
        free = shutil.disk_usage(place).free
        print(f"  Space at {place}: {size / GB:.1f} GB needed, {free / GB:.1f} GB free")
        if free < size:
            raise Problem(f"There is too little space at {place}.")
    print("\n  The models have their own licenses, Krea 2 and Identity Edit with restrictions. The links are in the README.")
    if not wish.yes and not yes("Accept the licenses and start the installation?"):
        return print("Cancelled, nothing was changed.")
    target.mkdir(parents=True, exist_ok=True)
    # Now, so an interrupted installation remembers the folders. The ZIP of GitHub unpacks into mAIndory-<branch>; an entry that is already there stays
    branch = {} if (target / "mAIndory.ini").exists() else {"Branch": "dev" if HERE.name.startswith("mAIndory-dev") else "main"}
    write(target, {"Modelle": root, "Bilder": pictures, **branch})

    step("2. ComfyUI")
    python = target / "venv/bin/python"
    if ready:
        print("  Already there, stays unchanged.")
    else:
        fresh = target / "entpackt"
        unpack(COMFY, fresh, "requirements.txt", COMFY_HASH)
        subprocess.run([sys.executable, "-m", "venv", target / "venv"], check=True)
        # /tmp often lies in the memory and is too small for these packages
        temp = fresh / "temp-pip"
        temp.mkdir()
        for packages in (TORCH, ["-r", fresh / "requirements.txt"]):
            print("  Downloading PyTorch, about 3 GB, this takes a while ..." if packages is TORCH else "  Downloading more packages ...")
            if subprocess.run([python, "-m", "pip", "install", "--no-cache-dir", "--disable-pip-version-check", "--quiet", "--progress-bar", "on", *packages], env={**os.environ, "TMPDIR": str(temp)}).returncode:
                raise Problem("The Python packages could not be installed, see the messages above. You can just start the installer again.")
        shutil.rmtree(temp)
        fresh.rename(comfy)  # last: only then the installation counts as complete

    step("3. Extensions for Krea 2")
    nodes = comfy / "custom_nodes"
    for name, url, proof, digest in extensions:
        if (nodes / name).exists():
            print(f"  {name}: already there.")
        else:
            unpack(url + ".tar.gz", nodes / name, proof, digest)

    step("4. Image models")
    if not todo:
        print("  All already there.")
    for i, file in enumerate(todo, 1):
        print(f"  {i} of {len(todo)}: {Path(file['path']).name} ({file['size'] / GB:.1f} GB)")
        download(file, root / file["path"])
    small = root / "vae_approx/lighttaew2_1.safetensors"
    if not small.exists():
        print("  Preview model")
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
    print("\n\033[32mDone.\033[0m")
    print("Start: " + (f"{python} {target / 'start.py'}" if wish.no_shortcut else "“mAIndory” in the start menu.") + " The first picture takes longer because the models are loaded.")
    print(f"The folders for pictures and models are in {target / 'mAIndory.ini'} and can be changed there.")
    if ready:
        print("If mAIndory was running, close its text window and start it again.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("target", nargs="?", help="installation folder, for example ~/mAIndory")
    parser.add_argument("--modelle", help="your own folder for the image models")
    parser.add_argument("--bilder", help="your own folder for the finished pictures")
    parser.add_argument("--kreaint8", action="store_true", help="also Krea 2 Turbo INT8, the more precise version of Krea 2 (12.6 GB)")
    parser.add_argument("--zimage", action="store_true", help="also Z-Image-Turbo (10 GB)")
    parser.add_argument("--chroma", action="store_true", help="also Chroma1-HD (14 GB)")
    parser.add_argument("--sdxl", action="store_true", help="also SDXL 1.0 (6.5 GB)")
    parser.add_argument("--extras", action="store_true", help="also sharpen photos, find things, copy poses, detect AI pictures (8.2 GB)")
    parser.add_argument("--chat", action="store_true", help="also Gemma 4 for the chat and for describing pictures (7.5 GB)")
    parser.add_argument("--video", action="store_true", help="also Wan 2.2 5B for short videos from pictures or text (18.1 GB)")
    parser.add_argument("--yes", action="store_true", help="ask no questions")
    parser.add_argument("--no-shortcut", action="store_true", help="create no icon")
    try:
        install(parser.parse_args())
    except (Problem, OSError, subprocess.SubprocessError, tarfile.TarError) as err:
        sys.exit(f"\n\033[31mError: {err}\033[0m")
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nCancelled. The next start continues from here.")
