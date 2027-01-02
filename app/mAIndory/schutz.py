"""Settings (mAIndory.ini), encrypted pictures and the start password, all behind the cog of the page."""
import asyncio
import base64
import functools
import itertools
import json
import mimetypes
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from email.utils import formatdate
from io import BytesIO

import av
import folder_paths
import nodes
import numpy as np
import torch
from aiohttp import web
from PIL import Image, ImageOps
from PIL.PngImagePlugin import PngInfo
from server import PromptServer

from . import ordner
from .tresor import Tresor, TresorError, derive, key_id

HOME = os.path.dirname(os.path.abspath(folder_paths.base_path))
INI = os.path.join(HOME, "mAIndory.ini")
SWITCH = "Verschlüsselung"
NAMES = ("Bilder", "Modelle", "Archiv", "SkySend", "Branch", "Turbo", "GemmaTurbo")
KINDS = "background_removal", "checkpoints", "diffusion_models", "loras", "text_encoders", "upscale_models", "vae", "vae_approx"  # as in start.ps1
VIDEO = ".mp4"
PICTURES = (".png", ".jpg", ".jpeg", ".webp", VIDEO)  # a video is handled like a picture
UPLOAD = re.compile(r"(eingabe|eingabe2|maske|haltung|anordnung|puppen|werkzeug|werkzeug2)(_[0-9]{1,3})?\.png")  # what the page sends, a further window with its number; each overwrites the one before
AGAIN = 76  # start.ps1 reads the settings again and starts the program again
WINDOWS = os.name == "nt"
is_reserved = getattr(os.path, "isreserved", lambda name: False)  # names like "con", which only Windows refuses
tresor = Tresor(os.path.join(HOME, "mAIndory-tresor.json"))
routes = PromptServer.instance.routes


# mAIndory.ini
def read_ini():
    try:
        with open(INI, encoding="utf-8-sig") as file:
            return file.read().splitlines()
    except FileNotFoundError:
        return []


def entry(name):
    found = [re.match(rf"\s*{name}\s*=\s*(.*)", line, re.I) for line in read_ini()]
    return next((x[1].strip().strip('"') for x in reversed(found) if x), "")


def write_ini(values):
    """Changes only these entries; comments and everything else stay. The last one of a name counts, as in einstellungen.ps1."""
    lines = read_ini()
    for name, value in values.items():
        at = [i for i, line in enumerate(lines) if re.match(rf"\s*{name}\s*=", line, re.I)]
        if at:
            lines[at[-1]] = f"{name}={value}"
        else:
            lines.append(f"{name}={value}")
    new = INI + ".neu"
    with open(new, "w", encoding="utf-8-sig", newline="\r\n") as file:
        file.write("\n".join(lines) + "\n")
    os.replace(new, INI)


def is_on(name):
    return entry(name).lower() in ("an", "ein", "ja")


switched_on = is_on(SWITCH)


def archive_folder():
    """The archive from mAIndory.ini, or "". Never the folder the pictures lie in right now: moving there would delete them."""
    path = entry("Archiv") and os.path.normpath(os.path.expandvars(entry("Archiv")))
    return "" if path and os.path.normcase(os.path.realpath(path)) == os.path.normcase(os.path.realpath(folder_paths.get_output_directory())) else path


def lasting():
    """The settings that only count from the next start, in a form to compare."""
    def place(name, default=""):
        return os.path.normcase(os.path.normpath(os.path.expandvars(entry(name) or default)))
    return place("Bilder"), place("Modelle", folder_paths.models_dir), entry("SkySend").rstrip("/"), entry("Branch").lower() or "main", is_on("Turbo"), is_on("GemmaTurbo")


ARCHIVE, STARTED = archive_folder(), lasting()  # the archive changes at once with the settings
REFUSED = bool(entry("Archiv")) and not ARCHIVE  # written by hand, another start would not help


updated = False  # a newer version lies there, but this one still runs


def needs_restart():
    return updated or lasting() != STARTED or bool(entry("Archiv")) and not ARCHIVE and not REFUSED


def wrong(values):
    """What is wrong with new settings, or "". A mistake here would keep mAIndory from starting."""
    if set(values) != set(NAMES) or not all(isinstance(x, str) and len(x) < 1000 and x.isprintable() and '"' not in x for x in values.values()):
        return "Die Angaben sind unvollständig oder enthalten verbotene Zeichen."
    for name in ("Bilder", "Modelle", *(["Archiv"] if values["Archiv"] else [])):
        path = os.path.expandvars(values[name])
        if not re.match(r"([A-Za-z]:\\.|\\\\[^\\]+\\[^\\]+)" if WINDOWS else "/.", path):
            return f"{name} braucht einen vollständigen Ordner, zum Beispiel " + (f"D:\\mAIndory\\{name}" if WINDOWS else f"/home/ich/mAIndory/{name}")
        try:
            for part in KINDS if name == "Modelle" else ("",):
                os.makedirs(os.path.join(path, part), exist_ok=True)
        except OSError:
            if not os.path.isdir(path):  # an existing one may be for reading only
                return f"Dieser Ordner lässt sich nicht anlegen: {path}"
    pictures, archive = (os.path.realpath(os.path.expandvars(values[x])) for x in ("Bilder", "Archiv"))
    if values["Archiv"] and os.path.normcase(pictures) == os.path.normcase(archive):
        return "Das Archiv braucht einen eigenen Ordner, nicht den für fertige Bilder."
    if values["SkySend"] and not re.fullmatch(r"https://[^\s\"/?#]+(/[^\s\"?#]*)?", values["SkySend"]):
        return "SkySend braucht eine Adresse, die mit https:// beginnt."
    if not {values["Turbo"], values["GemmaTurbo"]} <= {"an", "aus"}:
        return "Turbo kann nur an oder aus sein."
    return "" if values["Branch"] in ("main", "dev") else "Der Zweig kann nur main oder dev sein."


@routes.get("/mAIndory/settings")
async def get_settings(request):
    values, own = {name: entry(name) for name in NAMES}, folder_paths.models_dir
    # The page asks for a second folder; without one mAIndory.ini names ComfyUI's own
    if os.path.normcase(os.path.normpath(os.path.expandvars(values["Modelle"]))) == os.path.normcase(os.path.normpath(own)):
        values["Modelle"] = ""
    return web.json_response({**values, "own": own, "restart": needs_restart(), "choose": at_home(request)})


@routes.post("/mAIndory/settings")
async def post_settings(request):
    global ARCHIVE
    values = await request.json()
    if isinstance(values, dict) and values.get("Modelle") == "":
        values["Modelle"] = folder_paths.models_dir
    problem = await asyncio.to_thread(wrong, values)
    if problem:
        return web.json_response({"error": problem}, status=400)
    await asyncio.to_thread(write_ini, values)
    ARCHIVE = archive_folder()
    return web.json_response({"restart": needs_restart()})


def at_home(request):
    """Whether the window for folders can be seen: it opens on this computer, not where a distant browser runs."""
    return WINDOWS and request.url.host in ("127.0.0.1", "localhost")


window = ThreadPoolExecutor(1)  # a thread of its own, as Windows wants it
choosing = False


@routes.post("/mAIndory/folder")
async def choose_folder(request):
    """Lets someone choose a folder and returns its path, or "" if they closed the window."""
    global choosing
    data = await request.json()
    if not at_home(request):
        return web.json_response({"error": "Das Ordnerfenster öffnet sich nur an dem PC, auf dem mAIndory läuft."}, status=400)
    if choosing:
        return web.json_response({"error": "Das Ordnerfenster ist schon offen."}, status=409)
    choosing = True
    try:
        path = await asyncio.get_running_loop().run_in_executor(window, ordner.choose, str(data.get("title")), os.path.expandvars(str(data.get("start") or "")))
        return web.json_response({"path": path})
    except OSError:
        return web.json_response({"error": "Windows hat das Ordnerfenster nicht geöffnet. Trage den Pfad von Hand ein."}, status=500)
    finally:
        choosing = False


busy = []  # running functions that leave something behind if the program ends before them


def unbroken(function):
    """The program does not end by itself while this function runs."""
    @functools.wraps(function)
    def run(*values):
        busy.append(function)
        try:
            return function(*values)
        finally:
            busy.remove(function)
    return run


@routes.post("/mAIndory/restart")
async def restart(request):
    running, waiting = PromptServer.instance.prompt_queue.get_current_queue_volatile()
    if running or waiting or job["running"] or busy:
        return web.json_response({"error": "Es läuft noch ein Auftrag. Versuche es danach noch einmal."}, status=409)
    threading.Timer(.5, os._exit, [AGAIN]).start()  # after the answer
    return web.json_response({})


# Ends the program after the last page was closed, but only if start.ps1 started it
STARTED_HERE = "MAINDORY_BRANCH" in os.environ
opened, ending = 0., None  # when the page was last asked for; the running end_soon()


async def end_soon():
    while True:
        await asyncio.sleep(10)  # a page that is only loaded again is back by then
        if PromptServer.instance.sockets or tresor.locked:  # every open page keeps a connection, except the one that asks for the password
            return
        running, waiting = PromptServer.instance.prompt_queue.get_current_queue_volatile()
        if not (running or waiting or job["running"] or busy or time.monotonic() - opened < 10):
            os._exit(0)


@routes.post("/mAIndory/closed")
async def closed(request):
    global ending
    if STARTED_HERE and (not ending or ending.done()):
        ending = asyncio.create_task(end_soon())
    return web.json_response({})


# Encrypting and decrypting everything
job = {"running": False, "encrypt": False, "done": 0, "total": 0, "failed": 0, "error": ""}
stop = threading.Event()


def all_pictures():
    """Pictures of the page, its uploads and its previews. Training pictures stay readable, other programs need them."""
    found, uploads = [], folder_paths.get_input_directory()
    for folder in (folder_paths.get_output_directory(), folder_paths.get_temp_directory(), uploads):
        if os.path.isdir(folder):
            found += [x.path for x in os.scandir(folder) if x.is_file() and (UPLOAD.fullmatch(x.name) if folder == uploads else x.name.lower().endswith(PICTURES))]
    return found


def archived(name):
    """Where a picture of the archive lies, or None. Only a bare file name, so no path can lead elsewhere."""
    if not ARCHIVE or not isinstance(name, str) or name != os.path.basename(name) or not name.lower().endswith(PICTURES):
        return None
    path = os.path.join(ARCHIVE, name)
    return path if os.path.isfile(path) else None


def list_archive():
    """The names of all pictures in the archive, newest first like ComfyUI lists the others."""
    found = [(x.stat().st_mtime, x.name) for x in os.scandir(ARCHIVE) if x.is_file() and x.name.lower().endswith(PICTURES)] if ARCHIVE else []
    return [name for _, name in sorted(found, reverse=True)]


moving = threading.Lock()


@unbroken
def archive_picture(name, back):
    """Moves one picture into the archive or back; False if it is in neither place. The original goes only once the copy was read back."""
    folder, shelf = os.path.abspath(folder_paths.get_output_directory()), ARCHIVE
    source, target = (shelf, folder) if back else (folder, shelf)
    if not shelf or not isinstance(name, str) or name != os.path.basename(name) or not name.lower().endswith(PICTURES):
        return False
    source, target = os.path.join(source, name), os.path.join(target, name)
    with moving:
        if not os.path.isdir(shelf):
            raise OSError("drive missing")
        if os.path.samefile(shelf, folder):
            raise OSError("the same folder")  # the copy would be the original
        if not os.path.isfile(source):
            return os.path.isfile(target)  # done before, for example by another window
        sealed = WINDOWS and (switched_on or not back)  # in the archive always; elsewhere there is no encryption yet
        with open(source, "rb") as file:
            data = file.read()
        plain = tresor.decrypt(data)
        if bool(key_id(source)) != sealed:
            if sealed and not tresor.ready:
                raise TresorError("Im Archiv ist alles verschlüsselt, dafür fehlt noch der Schlüssel. Schalte zuerst im Zahnrad „Bilder verschlüsseln“ ein.")
            data = tresor.encrypt(plain) if sealed else plain
        there = os.path.exists(target)
        if not there:
            tresor.replace(target, data, plain, os.stat(source))
        elif tresor.read(target) != plain:
            raise FileExistsError
        else:  # left over from a move that was cut off
            tresor.convert(target, sealed)
        for attempt in range(10):
            try:
                os.remove(source)
                return True
            except FileNotFoundError:
                return True
            except PermissionError:  # the page is just loading it
                if attempt == 9:
                    if not there:
                        os.remove(target)
                    raise
                time.sleep(.2)


@routes.get("/mAIndory/archive")
async def get_archive(request):
    """Whether there is an archive. Its folder is only read when someone opens it."""
    if "names" not in request.query:
        return web.json_response({"on": bool(ARCHIVE)})
    try:
        return web.json_response({"names": await asyncio.to_thread(list_archive)})
    except OSError:
        return web.json_response({"error": "Der Archivordner ist nicht erreichbar. Ist das Laufwerk angeschlossen?"}, status=500)


@routes.post("/mAIndory/archive")
async def post_archive(request):
    data = await request.json()
    try:
        found = await asyncio.to_thread(archive_picture, data.get("name"), bool(data.get("back")))
        return web.json_response({} if found else {"error": "Die Datei ist nicht mehr im Ordner."}, status=200 if found else 410)
    except TresorError as err:
        return web.json_response({"error": str(err)}, status=400)
    except FileExistsError:
        return web.json_response({"error": "Am Ziel liegt schon ein anderes Bild mit diesem Namen."}, status=409)
    except OSError:
        return web.json_response({"error": "Die Datei ließ sich nicht verschieben und liegt noch am alten Ort. Ist das Laufwerk angeschlossen und genug Platz frei?"}, status=500)


def archive_keys():
    """The ids of the keys the archive needs. A missing drive needs none."""
    try:
        return keys_of(os.path.join(ARCHIVE, name) for name in list_archive())
    except OSError:
        return []


def keys_of(paths):
    found = []
    for path in paths:
        try:
            found.append(key_id(path))
        except OSError:
            pass  # deleted meanwhile
    return found


def convert_all(encrypt):
    try:
        paths = all_pictures()
        job["total"] = len(paths)
        for path in paths:
            if stop.is_set():
                break
            try:
                tresor.convert(path, encrypt)
            except FileNotFoundError:
                pass  # deleted meanwhile
            except (OSError, TresorError) as err:
                job["failed"] += 1
                job["error"] = str(err) if isinstance(err, TresorError) else "Eine Datei ließ sich nicht schreiben. Ist die Platte voll oder das Bild in einem anderen Programm offen?"
            job["done"] += 1
    finally:
        job["running"] = False


def state(archive=False):
    keys = keys_of(all_pictures())
    needed = {x.hex() for x in keys + (archive_keys() if archive else []) if x}
    return {"available": WINDOWS, "on": switched_on, "ready": tresor.ready, "has_key": bool(tresor.saved["current"]), "encrypted": sum(map(bool, keys)), "total": len(keys),
            "missing": bool(needed - set(tresor.secrets)) or bool(tresor.saved["current"] and not tresor.ready), "password": bool(tresor.saved["password"]), "job": dict(job)}


def act(data):
    global switched_on
    action, password = data.get("action"), data.get("password")
    if not WINDOWS and action not in ("off", "stop"):
        raise TresorError("Die Verschlüsselung gibt es bisher nur unter Windows.")
    if action == "create":
        if not tresor.saved["current"] and any(keys_of(all_pictures()) + archive_keys()):
            raise TresorError("Es gibt schon verschlüsselte Bilder. Gib zuerst ihren Wiederherstellungsschlüssel ein.")
        return {"code": tresor.create()}
    if action == "code":
        if tresor.saved["password"] and not (isinstance(password, str) and tresor.check(password)):
            raise TresorError("Das Passwort stimmt nicht.")
        return {"code": tresor.code()}
    if action == "recover":
        tresor.recover(str(data.get("code")), {x.hex() for x in keys_of(all_pictures()) + archive_keys() if x})
    elif action in ("on", "encrypt"):
        if not tresor.ready:
            raise TresorError("Der Schlüssel fehlt.")
    elif action not in ("off", "decrypt", "stop"):
        raise TresorError("Unbekannte Aktion.")
    if action in ("encrypt", "decrypt") and job["running"]:
        raise TresorError("Es läuft schon.")
    if action in ("on", "off", "encrypt", "decrypt"):  # a picture made meanwhile must not end up differently
        wanted = action in ("on", "encrypt")
        write_ini({SWITCH: "an" if wanted else "aus"})
        switched_on = wanted
    if action == "stop":
        stop.set()
    if action in ("encrypt", "decrypt"):
        stop.clear()
        job.update(running=True, encrypt=action == "encrypt", done=0, total=0, failed=0, error="")
        threading.Thread(target=convert_all, args=[action == "encrypt"]).start()  # no daemon: a file being written is finished
    return {}


@routes.get("/mAIndory/vault")
async def get_vault(request):
    return web.json_response(await asyncio.to_thread(state, "archive" in request.query) if "job" not in request.query else dict(job))


@routes.post("/mAIndory/vault")
async def post_vault(request):
    data = await request.json()
    try:
        return web.json_response(await asyncio.to_thread(act, data))
    except TresorError as err:
        return web.json_response({"error": str(err)}, status=400)
    except OSError:
        return web.json_response({"error": "mAIndory.ini oder der Schlüssel ließ sich nicht speichern."}, status=500)


@routes.get("/mAIndory/key")
async def get_key(request):
    """A key of its own for the waiting orders, which the browser keeps: they hold prompts and photos too."""
    return web.json_response({"on": switched_on, "key": derive(tresor.secrets[tresor.saved["current"]], b"orders").hex() if tresor.ready else ""})


@routes.post("/mAIndory/password")
async def post_password(request):
    data = await request.json()
    old, new = data.get("old"), data.get("new")
    if not isinstance(old, str) or not isinstance(new, str) or len(new) > 200 or 0 < len(new) < 4:
        return web.json_response({"error": "Das Passwort braucht mindestens 4 Zeichen."}, status=400)
    if tresor.saved["password"] and not await asyncio.to_thread(tresor.check, old):
        await asyncio.sleep(1)
        return web.json_response({"error": "Das bisherige Passwort stimmt nicht."}, status=400)
    try:
        await asyncio.to_thread(tresor.set_password, new)
    except (TresorError, OSError):
        return web.json_response({"error": "Das Passwort ließ sich nicht speichern."}, status=500)
    return web.json_response({})


def keep_import(name, data):
    """Stores a picture from elsewhere in the output folder, never over another one, and returns its new name."""
    data = tresor.decrypt(data)  # an encrypted copy comes back
    try:
        with Image.open(BytesIO(data)) as image:
            ending = {"PNG": ".png", "JPEG": ".jpg", "MPO": ".jpg", "WEBP": ".webp"}[image.format]
    except (OSError, KeyError, Image.DecompressionBombError):
        raise ValueError
    if switched_on:
        data = tresor.encrypt(data)
    stem = re.sub(r"[^\w ()+-]", "_", os.path.splitext(name)[0]).strip()[:100]
    if not stem or is_reserved(stem):
        stem = "bild"
    for number in itertools.count(1):
        file = f"{stem} ({number}){ending}" if number > 1 else stem + ending
        if archived(file):
            continue  # it may come back
        try:
            with open(os.path.join(folder_paths.get_output_directory(), file), "xb") as target:
                target.write(data)
            return file
        except FileExistsError:
            pass


@routes.post("/mAIndory/import")
async def post_import(request):
    try:
        return web.json_response({"name": await asyncio.to_thread(keep_import, request.query.get("name", ""), await request.read())})
    except ValueError:
        problem = "Das ist kein Bild als PNG, JPG oder WebP."
    except TresorError as err:
        problem = str(err)
    except web.HTTPRequestEntityTooLarge:
        problem = "Die Datei ist zu groß."
    except OSError:
        problem = "Das Bild ließ sich nicht speichern. Ist der Datenträger voll?"
    return web.json_response({"error": problem}, status=400)


one_try = asyncio.Lock()


@routes.post("/mAIndory/unlock")
async def unlock(request):
    data = await request.json()
    async with one_try:  # guesses wait for each other
        try:
            if data.get("code"):
                await asyncio.to_thread(tresor.unlock_with_code, str(data["code"]))
                return web.json_response({})
            if not tresor.locked or await asyncio.to_thread(tresor.unlock, str(data.get("password"))):
                return web.json_response({})
            problem = "Das Passwort stimmt nicht."
        except TresorError as err:
            problem = str(err)
        await asyncio.sleep(1)
    return web.json_response({"error": problem}, status=400)


@routes.post("/mAIndory/reveal")
async def reveal(request):
    """Asked before the page shows its private folders again: without a password whether one is needed, else whether it is right."""
    password = (await request.json()).get("password")
    if password is None or not tresor.saved["password"]:
        return web.json_response({"password": bool(tresor.saved["password"])})
    async with one_try:
        if await asyncio.to_thread(tresor.check, str(password)):
            return web.json_response({})
        await asyncio.sleep(1)
    return web.json_response({"error": "Das Passwort stimmt nicht."}, status=400)


# What ComfyUI itself reads and writes
def view_path(request):
    """The file a /view request means, or None. A picture that is no longer in its folder may lie in the archive."""
    name, folder = folder_paths.annotated_filepath(request.query.get("filename", ""))
    folder = folder or folder_paths.get_directory_by_type(request.query.get("type", "output"))
    if not name or not folder:
        return None
    path = os.path.abspath(os.path.join(folder, request.query.get("subfolder", ""), os.path.basename(name)))
    if os.path.commonpath((os.path.abspath(folder), path)) != os.path.abspath(folder):
        return None
    if os.path.isfile(path):
        return path
    return archived(os.path.basename(name)) if path == os.path.join(os.path.abspath(folder_paths.get_output_directory()), os.path.basename(name)) else None


def version(path):
    """Changes with the file. Its time alone would not: a new comment keeps it."""
    now = os.stat(path)
    return now.st_ino, now.st_size, now.st_mtime_ns


@functools.lru_cache(5000)
def head(path, _):
    """A PNG up to its pixels, as text: what it was made with and the comment. A video gives what it was made with in the same form, other files ""."""
    data, at = tresor.read(path), 8
    if path.lower().endswith(VIDEO):
        try:
            with av.open(BytesIO(data)) as video:
                text = b"tEXtprompt\0" + video.metadata.get("prompt", "").encode("ascii", "backslashreplace")
        except av.FFmpegError:
            return ""  # it is damaged
        return base64.b64encode(b"\x89PNG\r\n\x1a\n" + (len(text) - 4).to_bytes(4, "big") + text + bytes(4)).decode()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ""
    while at < len(data) and data[at + 4:at + 8] != b"IDAT":
        at += int.from_bytes(data[at:at + 4], "big") + 12
    return base64.b64encode(data[:at]).decode() if at < len(data) else ""  # else it is damaged


@routes.post("/mAIndory/heads")
async def post_heads(request):
    """Time and head of many pictures at once. Asked one by one, a full folder takes minutes from afar."""
    names, folder = await request.json(), os.path.abspath(folder_paths.get_output_directory())

    def read():
        there, found = {x for x in os.listdir(folder) if x.lower().endswith(PICTURES)}, {}
        for name in names:
            path = os.path.join(folder, name) if name in there else archived(name)
            if not path:
                continue
            try:
                found[name] = os.path.getmtime(path), head(path, version(path))
            except (OSError, TresorError):
                pass  # deleted meanwhile, or its key is missing
        return found
    return web.json_response(await asyncio.to_thread(read))


@functools.lru_cache(500)
def shrunk(path, _):
    """A small copy for overviews, kept only in memory: on the disk it would be readable. Of a video its first picture."""
    data = BytesIO(tresor.read(path))
    if path.lower().endswith(VIDEO):
        try:
            with av.open(data) as video:
                still, data = next(video.decode(video=0)).to_image(), BytesIO()
        except (av.FFmpegError, IndexError, StopIteration):
            raise ValueError("no video")
        still.save(data, "BMP")
    with Image.open(data) as image:
        image = ImageOps.exif_transpose(image)
        image = image.convert("RGBA" if image.has_transparency_data else "RGB")
        scale = 512 / min(image.size)  # the shorter side, the tiles crop the longer one
        if scale < 1:
            image.thumbnail([round(x * scale) for x in image.size])
        file = BytesIO()
        image.save(file, "WEBP", quality=80)
        return file.getvalue()


def small(request):
    try:
        path = view_path(request)
        if path:
            return web.Response(body=shrunk(path, version(path)), headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Content-Type": "image/webp"})
    except (OSError, ValueError, SyntaxError, TresorError, Image.DecompressionBombError):
        pass
    return shown(request)  # the whole one, or what is wrong with it


def shown(request):
    try:
        path = view_path(request)
        film = bool(path) and path.lower().endswith(VIDEO)  # sent by ComfyUI it would stay open while someone watches it, and could not be deleted
        if not path or not film and not key_id(path) and os.path.dirname(path) != ARCHIVE:
            return None  # ComfyUI answers, but it does not know the archive
    except (OSError, ValueError):
        return None
    # The browser must not keep a readable copy on the disk
    headers = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Content-Type": mimetypes.guess_type(path)[0] or "application/octet-stream"}
    try:
        data = tresor.read(path)
        headers["Last-Modified"] = formatdate(os.path.getmtime(path), usegmt=True)  # like ComfyUI does for the others
    except TresorError as err:
        return web.Response(status=409, text=str(err))
    part = re.fullmatch(r"bytes=(\d+)-(\d*)", request.headers.get("Range", ""))  # a player leaves the end open
    if not part or int(part[1]) >= len(data) or part[2] and int(part[1]) > int(part[2]):
        return web.Response(body=data, headers=headers)
    piece = data[int(part[1]):int(part[2]) + 1 if part[2] else None]
    return web.Response(status=206, body=piece, headers={**headers, "Content-Range": f"bytes {part[1]}-{int(part[1]) + len(piece) - 1}/{len(data)}"})


async def keep_upload(request):
    """Stores a picture sent by this page encrypted, without a readable file in between."""
    post = await request.post()  # ComfyUI gets the same one if this returns None
    image = post.get("image")
    known = UPLOAD.fullmatch(getattr(image, "filename", None) or "")
    name = known and known[0]
    if not name or post.get("type", "input") != "input" or post.get("subfolder"):
        return None

    def keep():
        with open(os.path.join(folder_paths.get_input_directory(), name), "wb") as file:
            file.write(tresor.encrypt(image.file.read()))
    await asyncio.to_thread(keep)
    return web.json_response({"name": name, "subfolder": "", "type": "input"})


def flush(name):
    """ComfyUI leaves a saved list to Windows, which writes it later: after a blue screen it was full of zeros."""
    try:
        with open(os.path.join(folder_paths.get_user_directory(), "default", name), "r+b") as file:
            os.fsync(file.fileno())
    except OSError as err:  # it is saved, only not for certain yet
        print("flush:", err)


@web.middleware
async def protect(request, handler):
    global opened
    path = request.path.removeprefix("/api")
    if path == "/extensions/mAIndory/index.html":
        opened = time.monotonic()
    # The bare address belongs to ComfyUI. Locked it could not ask for the password, and under an address of its own people expect mAIndory
    if request.path == "/" and (tresor.locked or request.url.host not in ("127.0.0.1", "localhost")):
        return web.Response(status=302, headers={"Location": "/extensions/mAIndory/index.html"})
    if tresor.locked and path not in ("/mAIndory/unlock", "/extensions/mAIndory/sprache.js"):  # the page that asks for the password needs its texts
        if path in ("/extensions/mAIndory/index.html", "/extensions/mAIndory/editor.html"):
            return web.FileResponse(os.path.join(os.path.dirname(__file__), "web", "gesperrt.html"))
        return web.Response(status=423, text="mAIndory ist gesperrt. Lade die Seite neu und gib dein Passwort ein.")
    answer = None
    if request.method == "GET" and path == "/view":
        answer = await asyncio.to_thread(small if "small" in request.query else shown, request)
    elif request.method == "POST" and switched_on and path in ("/prompt", "/upload/image"):
        if not tresor.ready:  # better no picture than a readable one nobody expects
            return web.Response(status=409, text="Die Verschlüsselung ist an, aber der Schlüssel fehlt. Klick auf das Zahnrad oben rechts.")
        if path == "/upload/image":
            answer = await keep_upload(request)
    if answer is None:  # an answer without extras counts as false
        answer = await handler(request)
    if request.method == "POST" and path.startswith("/userdata/") and answer.status == 200:
        await asyncio.to_thread(flush, request.match_info["file"])
    # oauth2-proxy asks for gzip by itself and unpacks it before the slow part of the way; deflate it passes on
    if (path == "/mAIndory/heads" or path.startswith("/extensions/mAIndory/") and path.endswith((".html", ".js", ".json"))) and "gzip" in request.headers.get("Accept-Encoding", ""):
        answer.enable_compression(web.ContentCoding.deflate)
    return answer

PromptServer.instance.app.middlewares.append(protect)


@web.middleware
async def come_in(request, handler):
    """ComfyUI refuses everyone sent by another website, so also after a login in front of it. The browser then calls the page once more, now from here. Only for opening the page itself."""
    if request.method == "GET" and request.headers.get("Sec-Fetch-Site") == "cross-site" and request.headers.get("Sec-Fetch-Dest") == "document" and request.path in ("/", "/extensions/mAIndory/index.html", "/extensions/mAIndory/editor.html"):
        return web.Response(text='<!DOCTYPE html><meta http-equiv="refresh" content="0">', content_type="text/html", headers={"Cache-Control": "no-store"})
    return await handler(request)

PromptServer.instance.app.middlewares.insert(0, come_in)  # before the one that refuses

plain_save, plain_load = nodes.SaveImage.save_images, nodes.LoadImage.load_image


def save_images(self, images, filename_prefix="ComfyUI", prompt=None, extra_pnginfo=None):
    """Like SaveImage of ComfyUI, but the picture is encrypted before it reaches the disk. PreviewImage uses it too."""
    if not switched_on:
        return plain_save(self, images, filename_prefix, prompt, extra_pnginfo)
    folder, name, counter, subfolder, _ = folder_paths.get_save_image_path(filename_prefix + self.prefix_append, self.output_dir, images[0].shape[1], images[0].shape[0])
    info, results = PngInfo(), []
    for key, value in {**({"prompt": prompt} if prompt is not None else {}), **(extra_pnginfo or {})}.items():
        info.add_text(key, json.dumps(value))
    for number, image in enumerate(images, counter):
        file, memory = f"{name.replace('%batch_num%', str(number - counter))}_{number:05}_.png", BytesIO()
        Image.fromarray(np.clip(255. * image.cpu().numpy(), 0, 255).astype(np.uint8)).save(memory, "PNG", pnginfo=info, compress_level=self.compress_level)
        with open(os.path.join(folder, file), "wb") as target:
            target.write(tresor.encrypt(memory.getvalue()))
        results.append({"filename": file, "subfolder": subfolder, "type": self.type})
    return {"ui": {"images": results}, "result": (images,)}


def load_image(self, image):
    path = folder_paths.get_annotated_filepath(image)
    if not key_id(path):
        return plain_load(self, image)
    with Image.open(BytesIO(tresor.read(path))) as found:
        found = ImageOps.exif_transpose(found)  # photos of a phone often lie on their side and only say so
        pixels = torch.from_numpy(np.array(found.convert("RGBA")).astype(np.float32) / 255.)[None]
        clear = "A" in found.getbands() or "transparency" in found.info
    return pixels[..., :3], 1. - pixels[..., 3] if clear else torch.zeros((1, 64, 64))

nodes.SaveImage.save_images, nodes.LoadImage.load_image = save_images, load_image


class Sealed:
    """A video that is encrypted before it reaches the disk."""

    def __init__(self, video):
        self.video = video

    def __getattr__(self, name):
        return getattr(self.video, name)

    def save_to(self, path, *how, **more):
        memory = BytesIO()
        self.video.save_to(memory, *how, **more)
        with open(path, "wb") as target:
            target.write(tresor.encrypt(memory.getvalue()))


plain_video = nodes.NODE_CLASS_MAPPINGS["SaveVideo"].execute.__func__  # ComfyUI loads its own nodes before this one


def save_video(cls, video, *how, **more):
    return plain_video(cls, Sealed(video) if switched_on else video, *how, **more)

nodes.NODE_CLASS_MAPPINGS["SaveVideo"].execute = classmethod(save_video)
