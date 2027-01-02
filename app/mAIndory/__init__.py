"""Serves web/index.html as a simple page at /extensions/mAIndory/index.html."""
import asyncio
import base64
import ctypes
import glob
import hashlib
import json
import logging
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
import zlib
from io import BytesIO
from urllib.parse import parse_qs, urlsplit

import folder_paths
import psutil
import torch
from comfyui_version import __version__ as COMFY
from aiohttp import ClientError, ClientSession, ClientTimeout, web
from PIL import Image, ImageOps
from server import PromptServer

from . import absturz, erkennung, erneuern, prozesse, schutz, stellen
from .family import detect_file
from .schutz import HOME, archived, entry, is_reserved, tresor, unbroken
from .tresor import TresorError, key_id

NODE_CLASS_MAPPINGS = {}
WEB_DIRECTORY = "./web"

# Download pages call every full model a "checkpoint", so newer models are also found in that folder
for path in folder_paths.get_folder_paths("checkpoints"):
    folder_paths.add_model_folder_path("diffusion_models", path)
# Only this page reads this folder: uncensored models that could also edit photos, offered here only for text and for pictures proven to be made from text
ONLY_TEXT = os.path.join(folder_paths.base_path, "models_nur_text")
folder_paths.add_model_folder_path("diffusion_models", ONLY_TEXT)
# The folder from mAIndory.ini, if it is another one than ComfyUI's own; start.ps1 has told ComfyUI about it. A change counts from the next start
SECOND = os.path.normpath(os.path.expandvars(entry("Modelle") or folder_paths.models_dir))
PAIRS = []  # the same folder here and there
if os.path.normcase(SECOND) != os.path.normcase(os.path.normpath(folder_paths.models_dir)) and os.path.join(SECOND, "loras") in map(os.path.normpath, folder_paths.get_folder_paths("loras")):
    PAIRS = [(os.path.join(folder_paths.models_dir, x), os.path.join(SECOND, x)) for x in ("checkpoints", "diffusion_models", "loras")] + [(ONLY_TEXT, os.path.join(SECOND, "models_nur_text"))]
    folder_paths.add_model_folder_path("diffusion_models", PAIRS[-1][1])
for path in (folder_paths.models_dir, SECOND):
    for name in ("ai_detection", "trufor"):
        folder_paths.add_model_folder_path(name, os.path.join(path, name))

# ComfyUI's compiler crashes the graphics driver when Gemma 4 writes with room for a long answer (ComfyUI 0.50.0, "illegal memory access",
# https://github.com/Comfy-Org/ComfyUI/issues/17115). This is ComfyUI's own switch for one model; pictures keep the compiler.
# GemmaTurbo in mAIndory.ini leaves it on, to try it again
try:
    from comfy.text_encoders.gemma4 import Gemma4Transformer

    build_gemma = Gemma4Transformer.__init__

    def without_compiler(self, *args, **kwargs):
        build_gemma(self, *args, **kwargs)
        self.graph_dynamic_vbar_blocks = schutz.is_on("GemmaTurbo")

    Gemma4Transformer.__init__ = without_compiler
except (ImportError, AttributeError) as err:  # another ComfyUI; everything else still works
    print("mAIndory: Gemma 4 runs with the compiler of ComfyUI, the chat may crash:", err)


def other_place(path):
    """Where this file would lie in the other model folder, and whether it now lies in the second one. None for a file elsewhere."""
    for own, second in PAIRS:
        for here, there in ((own, second), (second, own)):
            if os.path.normcase(path).startswith(os.path.normcase(here) + os.sep):
                return there + path[len(here):], here == second
    return None


def scan(folder):
    return {name: detect_file(folder_paths.get_full_path(folder, name) or "") for name in folder_paths.get_filename_list(folder)}


def families():
    # SDXL loads from checkpoints, the newer models from diffusion_models; a file in the wrong one of the two could not be loaded
    full = {name: found for name, found in scan("checkpoints").items() if found[0] == "SDXL"}
    newer = {name: found for name, found in scan("diffusion_models").items() if found[0] != "SDXL"}
    loras = scan("loras")

    def places(folder, names):
        return {name: place[1] for name in names if (place := other_place(folder_paths.get_full_path(folder, name) or ""))}
    return {"loras": loras, "models": {**full, **newer}, "second": SECOND if PAIRS else "",
            "places": {"loras": places("loras", loras), "models": {**places("checkpoints", full), **places("diffusion_models", newer)}}}


@PromptServer.instance.routes.get("/mAIndory/families")
async def get_families(request):
    return web.json_response(await asyncio.to_thread(families))


sensors = prozesse.Counters(r"\Thermal Zone Information(*)\High Precision Temperature")


def board_temperature():
    """Warmest sensor Windows offers without admin rights, in Celsius, or None. It sits near the CPU, the core itself is hotter."""
    if os.name != "nt":
        known = psutil.sensors_temperatures()
        name = next((x for x in ("coretemp", "k10temp", "zenpower", "cpu_thermal", "acpitz") if known.get(x)), None)
        return max(x.current for x in known[name]) if name else None
    found = [x / 10 - 273.15 for _, x in sensors.read()[0]]
    return max((x for x in found if 0 < x < 130), default=None)  # tenths of Kelvin; 0 means no sensor


def nvidia(*wanted):
    """The wanted values of each graphics card as texts; nothing without an NVIDIA card or an answer."""
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=" + ",".join(wanted), "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=5, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [[x.strip() for x in line.split(",")] for line in out.splitlines()]


def load():
    """Usage of the whole computer, not only of this program; memory in bytes."""
    ram = psutil.virtual_memory()
    found = {"ram": [ram.total - ram.available, ram.total]}
    try:
        *numbers, heat = nvidia("utilization.gpu", "memory.used", "memory.total", "temperature.gpu")[0]
        gpu, used, total = (float(x) for x in numbers)
        found.update(gpu=gpu, vram=[used * 2**20, total * 2**20])
        found["gpu_temp"] = float(heat)  # last: some cards answer "[N/A]"
    except (ValueError, IndexError):
        if "gpu" not in found and (card := prozesse.card()):  # without either the page leaves these two out
            found.update(gpu=card["load"], vram=[card["used"], card["total"]], gpu_temp=card["heat"])
    return found


class FileOperation(ctypes.Structure):
    """SHFILEOPSTRUCTW of the Windows API."""
    _fields_ = [("hwnd", ctypes.c_void_p), ("func", ctypes.c_uint), ("source", ctypes.c_wchar_p), ("target", ctypes.c_wchar_p), ("flags", ctypes.c_ushort),
                ("aborted", ctypes.c_int), ("mappings", ctypes.c_void_p), ("title", ctypes.c_wchar_p)]


def recycle(path, warn=0):
    """Moves a file to the recycle bin of Windows or the trash of the Linux desktop."""
    if os.name != "nt":
        if subprocess.run(["gio", "trash", path], stdin=subprocess.DEVNULL).returncode or os.path.exists(path):
            raise OSError("trash refused the file")
        return
    # 3 = delete; undo, no confirmation, silent, no error window. The list of files ends with a double zero
    job = FileOperation(func=3, source=path + "\0", flags=0x40 | 0x10 | 0x4 | 0x400 | warn)
    if ctypes.windll.shell32.SHFileOperationW(ctypes.byref(job)) or job.aborted or os.path.exists(path):
        raise OSError("recycle bin refused the file")


def picture_path(name):
    """Where a picture of the output folder or the archive lies, or None. Only names the folder really contains, so no path can lead elsewhere."""
    folder = os.path.abspath(folder_paths.get_output_directory())
    return os.path.join(folder, name) if name in os.listdir(folder) and name.lower().endswith(schutz.PICTURES) else archived(name)


def recycle_picture(name):
    """Recycles one picture of the output folder or the archive; False if there is no such picture."""
    path = picture_path(name)
    if path:
        recycle(path, 0x4000 if os.path.dirname(path) == schutz.ARCHIVE else 0)  # Windows asks if that drive has no bin
    return bool(path)


def without_loras(data, names):
    """The same PNG without these LoRAs in its stored graph, every other byte unchanged; None if it does not name them."""
    at = 8
    while data.startswith(b"\x89PNG") and at < len(data):
        end = at + 12 + int.from_bytes(data[at:at + 4])
        if data[at + 4:at + 8] == b"tEXt" and data.startswith(b"prompt\0", at + 8):
            graph = json.loads(data[at + 15:end - 4])
            gone = [key for key, x in graph.items() if x["class_type"] in ("LoraLoader", "LoraLoaderModelOnly") and x["inputs"]["lora_name"] in names]
            for key in gone:
                before = graph.pop(key)["inputs"]
                # What came out of the LoRA now comes from where the LoRA got it
                for x in graph.values():
                    x["inputs"] = {field: before[("model", "clip")[value[1]]] if isinstance(value, list) and value[:1] == [key] else value for field, value in x["inputs"].items()}
            chunk = b"tEXtprompt\0" + json.dumps(graph).encode()
            return data[:at] + (len(chunk) - 4).to_bytes(4) + chunk + zlib.crc32(chunk).to_bytes(4) + data[end:] if gone else None
        at = end
    return None


COMMENT = b"iTXtComment\0"


def with_comment(data, text):
    """The same PNG with this comment instead of the old one, every other byte unchanged; None if it is no PNG."""
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    parts, at = [data[:8]], 8
    while at < len(data):
        end = at + 12 + int.from_bytes(data[at:at + 4])
        if not data.startswith(COMMENT, at + 4):
            parts.append(data[at:end])
        at = end
    if text:
        # Not compressed, no language, no translated keyword. In front, so the page finds it without loading the picture
        chunk = COMMENT + b"\0\0\0\0" + text.encode()
        parts.insert(2, (len(chunk) - 4).to_bytes(4) + chunk + zlib.crc32(chunk).to_bytes(4))
    return b"".join(parts)


def set_comment(name, text):
    path = picture_path(name)
    new = path and with_comment(tresor.read(path), text.replace("\0", "").strip()[:2000])
    if new:
        tresor.replace(path, tresor.encrypt(new) if key_id(path) else new, new)
    return bool(new)


@PromptServer.instance.routes.post("/mAIndory/comment")
async def post_comment(request):
    data = await request.json()
    try:
        found = await asyncio.to_thread(set_comment, data.get("name"), data.get("text"))
    except (TypeError, AttributeError, ValueError):
        found = False
    except TresorError as err:
        return web.json_response({"error": str(err)}, status=400)
    except OSError:
        return web.json_response({"error": "Die Datei ließ sich nicht speichern."}, status=500)
    return web.json_response({}, status=200 if found else 410)


def drop_loras(name, loras):
    path = picture_path(name)
    new = path and without_loras(tresor.read(path), loras)
    if new:
        tresor.replace(path, tresor.encrypt(new) if key_id(path) else new, new)
    return bool(new)


@PromptServer.instance.routes.post("/mAIndory/drop-loras")
async def post_drop_loras(request):
    data = await request.json()
    try:
        found = await asyncio.to_thread(drop_loras, data.get("name"), data.get("loras") or [])
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):  # not written by this page
        found = False
    except TresorError as err:
        return web.json_response({"error": str(err)}, status=400)
    except OSError:
        return web.json_response({"error": "Die Datei ließ sich nicht speichern."}, status=500)
    return web.json_response({}, status=200 if found else 410)


@PromptServer.instance.routes.post("/mAIndory/delete")
async def delete_picture(request):
    name = (await request.json()).get("name")
    try:
        found = isinstance(name, str) and await asyncio.to_thread(recycle_picture, name)
    except OSError:
        return web.json_response({}, status=500)
    return web.json_response({}, status=200 if found else 404)


def file_path(name, model):
    """Where a model or LoRA of the page lies, or None. Only names from ComfyUI's own lists, so no path can lead elsewhere."""
    def find(folder):
        return folder_paths.get_full_path(folder, name) if name in folder_paths.get_filename_list(folder) else None
    if not model:
        return find("loras")
    path = find("checkpoints")
    return path if path and detect_file(path)[0] == "SDXL" else find("diffusion_models")  # as in families()


@PromptServer.instance.routes.post("/mAIndory/delete-file")
async def delete_file(request):
    data = await request.json()
    path = await asyncio.to_thread(file_path, data.get("name"), data.get("model"))
    if not path:
        return web.json_response({}, status=410)
    try:
        await asyncio.to_thread(recycle, path, 0x4000)  # Windows asks if the file is too big for the bin and would be gone for good
    except OSError:
        return web.json_response({}, status=500)
    return web.json_response({})


moving = {"running": False, "done": 0, "total": 0, "error": ""}


@unbroken
def move_file(path, target):
    """The original goes only once the copy is complete, so a file is never lost on the way."""
    part, folder = target + ".teil", os.path.dirname(target)  # ComfyUI does not list this ending
    try:
        os.makedirs(folder, exist_ok=True)
        if os.stat(path).st_dev == os.stat(folder).st_dev:
            return os.rename(path, target)
        if shutil.disk_usage(folder).free < moving["total"] + 2 ** 29:
            moving["error"] = "Auf dem anderen Laufwerk ist nicht genug Platz."
            return
        with open(path, "rb") as source, open(part, "wb") as copy:
            while block := source.read(2 ** 24):
                copy.write(block)
                moving["done"] += len(block)
            copy.flush()
            os.fsync(copy.fileno())
        if os.path.getsize(part) != moving["total"]:
            raise OSError("incomplete copy")
        os.replace(part, target)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass  # someone else removed it, then the copy is the only one
        except OSError:
            os.remove(target)
            raise
    except OSError:
        moving["error"] = "Die Datei ließ sich nicht verschieben und liegt noch am alten Ort. Vielleicht wird sie gerade benutzt oder das Laufwerk fehlt. Versuche es gleich noch einmal."
    finally:
        if os.path.exists(part):
            os.remove(part)
        moving["running"] = False


@PromptServer.instance.routes.get("/mAIndory/move")
async def get_move(request):
    return web.json_response(moving)


@PromptServer.instance.routes.post("/mAIndory/move")
async def post_move(request):
    data = await request.json()
    path = await asyncio.to_thread(file_path, data.get("name"), data.get("model"))
    place = other_place(path) if path else None
    if not place:
        return web.json_response({"error": "Diese Datei lässt sich nicht verschieben. Vielleicht liegt sie nicht mehr im Ordner."}, status=410)
    if os.path.exists(place[0]):
        return web.json_response({"error": "Im anderen Ordner liegt schon eine Datei mit diesem Namen."}, status=409)
    running, waiting = PromptServer.instance.prompt_queue.get_current_queue_volatile()
    if running or waiting or moving["running"]:
        return web.json_response({"error": "Es läuft noch ein Auftrag. Versuche es danach noch einmal."}, status=409)
    moving.update(running=True, done=0, total=os.path.getsize(path), error="")
    threading.Thread(target=move_file, args=(path, place[0])).start()
    return web.json_response({})


def clean_copy(source, target, clear=False):
    """Saves the picture again without the stored prompt, on request with its transparency."""
    with Image.open(BytesIO(tresor.read(source))) as image:
        image = ImageOps.exif_transpose(image)  # the note about its direction goes, too
        copy = image.convert("RGBA" if clear and ("A" in image.getbands() or "transparency" in image.info) else "RGB")
    copy.info = {}
    copy.save(target)


@unbroken
def save_training(name, pictures):
    """Copies pictures as 001.png, 002.png, ... with a text file each into Training/<name> of the output folder, packs them also as <name>.zip and returns that folder."""
    sources = [picture_path(picture["name"]) for picture in pictures]
    if not all(sources):
        raise LookupError
    target = os.path.join(os.path.abspath(folder_paths.get_output_directory()), "Training", name)
    if os.path.exists(target + ".zip"):
        raise FileExistsError
    os.makedirs(target)  # fails if it exists, so nothing is ever overwritten
    try:
        for number, (source, picture) in enumerate(zip(sources, pictures), 1):
            path = os.path.join(target, f"{number:03}")
            clean_copy(source, path + ".png")
            with open(path + ".txt", "w", encoding="utf-8") as file:
                file.write(" ".join(picture["text"].split()))
        shutil.make_archive(target, "zip", target)
    except BaseException:
        shutil.rmtree(target, ignore_errors=True)
        if os.path.exists(target + ".zip"):
            os.remove(target + ".zip")
        raise
    return target


@PromptServer.instance.routes.post("/mAIndory/training")
async def post_training(request):
    data = await request.json()
    name, pictures = data.get("name"), data.get("pictures")
    if not isinstance(name, str) or not re.fullmatch(r"[\w-]([\w -]{0,58}[\w-])?", name) or is_reserved(name) or not pictures:
        return web.json_response({}, status=400)
    try:
        return web.json_response({"folder": await asyncio.to_thread(save_training, name, pictures)})
    except LookupError:
        return web.json_response({}, status=404)
    except FileExistsError:
        return web.json_response({}, status=409)
    except (OSError, TresorError):
        return web.json_response({}, status=500)


def detector():
    return erkennung.find(folder_paths.get_folder_paths("ai_detection"))


@PromptServer.instance.routes.get("/mAIndory/detect")
async def get_detect(request):
    return web.json_response({"ready": bool(detector())})


@PromptServer.instance.routes.post("/mAIndory/detect")
async def post_detect(request):
    """The picture is only looked at, never stored."""
    folder = detector()
    if not folder:
        return web.json_response({}, status=410)
    try:
        return web.json_response({"score": await asyncio.to_thread(erkennung.estimate, folder, await request.read())})
    except web.HTTPRequestEntityTooLarge:
        problem = "Die Datei ist zu groß."
    except (OSError, Image.DecompressionBombError):
        problem = "Das ist kein Bild als PNG, JPG oder WebP."
    return web.json_response({"error": problem}, status=400)


def trufor():
    return stellen.find(folder_paths.get_folder_paths("trufor"))


one_map = asyncio.Lock()  # each needs 3 GB of memory


@PromptServer.instance.routes.get("/mAIndory/changed")
async def get_changed(request):
    return web.json_response({"ready": bool(trufor())})


@PromptServer.instance.routes.post("/mAIndory/changed")
async def post_changed(request):
    """A map of the spots that were probably changed. The picture is only looked at, never stored."""
    folder = trufor()
    if not folder:
        return web.json_response({}, status=410)
    try:
        data = await request.read()
        with Image.open(BytesIO(data)):
            pass
        async with one_map:
            made = await asyncio.to_thread(subprocess.run, [sys.executable, "-I", "-B", stellen.__file__, folder], input=data, stdout=subprocess.PIPE, timeout=300, check=True,
                                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return web.json_response({"picture": "data:image/jpeg;base64," + base64.b64encode(made.stdout).decode()})
    except web.HTTPRequestEntityTooLarge:
        problem = "Die Datei ist zu groß."
    except subprocess.SubprocessError:  # its reason is in the text window
        problem = "Die Karte ließ sich nicht berechnen. Ist die Datei beschädigt oder der Arbeitsspeicher voll?"
    except (OSError, Image.DecompressionBombError):
        problem = "Das ist kein Bild als PNG, JPG oder WebP."
    return web.json_response({"error": problem}, status=400)


CIVITAI = "https://civitai.com"


def checksum(path):
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


@PromptServer.instance.routes.post("/mAIndory/source")
async def find_source(request):
    """Asks Civitai for the page of a model or LoRA. Only the checksum of the file is sent, and only when someone clicks."""
    data = await request.json()
    path = await asyncio.to_thread(file_path, data.get("name"), data.get("model"))
    if not path:
        return web.json_response({}, status=410)
    try:
        digest = await asyncio.to_thread(checksum, path)
    except OSError:
        return web.json_response({}, status=410)
    try:
        async with ClientSession(timeout=ClientTimeout(total=30)) as session, session.get(f"{CIVITAI}/api/v1/model-versions/by-hash/{digest}") as answer:
            if answer.status == 404:
                return web.json_response({"sha256": digest}, status=404)
            answer.raise_for_status()
            found = await answer.json()
        url = f"{CIVITAI}/models/{int(found['modelId'])}?modelVersionId={int(found['id'])}"
        said = found.get("trainedWords")
        words = [" ".join(x.split()).strip(" ,")[:500] for x in said if isinstance(x, str)] if isinstance(said, list) else []
        return web.json_response({"url": url, "title": str(found["model"]["name"]), "sha256": digest, "words": [x for x in words if x],
                                  "base": str(found.get("baseModel") or "")[:60]})
    except (ClientError, OSError, ValueError, KeyError, TypeError):  # a timeout is an OSError too
        return web.json_response({"sha256": digest}, status=502)


@PromptServer.instance.routes.post("/mAIndory/page")
async def read_page(request):
    """The description of a model at Civitai or Hugging Face, only when someone clicks. ComfyUI's --offline keeps the page itself from asking."""
    try:
        url = urlsplit(str((await request.json()).get("url")))
        host = (url.hostname or "").removeprefix("www.")
    except (ValueError, AttributeError):
        return web.json_response({}, status=400)
    civitai = host in ("civitai.com", "civitai.red", "civitai.green") and re.match(r"/models/(\d+)", url.path)
    face = host == "huggingface.co" and re.match(r"/([\w.-]+/[\w.-]+)", url.path)
    if not civitai and not face:
        return web.json_response({}, status=400)
    source = f"{CIVITAI}/api/v1/models/{civitai[1]}" if civitai else f"https://huggingface.co/{face[1]}/raw/main/README.md"
    try:
        async with ClientSession(timeout=ClientTimeout(total=30)) as session, session.get(source) as answer:
            if answer.status in (401, 403, 404):
                return web.json_response({}, status=404)
            answer.raise_for_status()
            if face:
                return web.json_response({"texts": [await answer.text()]})
            found = await answer.json()
        versions, wanted = found.get("modelVersions") or [{}], parse_qs(url.query).get("modelVersionId")
        version = next((x for x in versions if [str(x.get("id"))] == wanted), versions[0])
        return web.json_response({"texts": [str(x.get("description") or "") for x in (version, found)]})
    except (ClientError, OSError, ValueError, AttributeError, TypeError):  # a timeout is an OSError too
        return web.json_response({}, status=502)


BRANCH = "dev" if os.environ.get("MAINDORY_BRANCH") == "dev" else "main"
NEWEST = {
    "mAIndory": (f"https://raw.githubusercontent.com/LuckyTriple7/mAIndory/{BRANCH}/Install-mAIndory.ps1", r"(?m)^\$version = '([\d.]+)'"),
    "comfy": ("https://api.github.com/repos/Comfy-Org/ComfyUI/releases/latest", r'"tag_name":\s*"v([\d.]+)"'),
}


async def newest(session, url, pattern):
    """The version number at this address, "" if there is none, None if it could not be read."""
    try:
        async with session.get(url) as answer:
            if answer.status == 404:
                return ""
            answer.raise_for_status()
            found = re.search(pattern, await answer.text())
        return found and found[1]
    except (ClientError, OSError, ValueError):  # a timeout is an OSError too
        return None


@PromptServer.instance.routes.get("/mAIndory/version")
async def get_version(request):
    """What is installed; GitHub is only asked for newer versions when the page is opened or someone clicks."""
    found = {"comfy": COMFY, "branch": BRANCH, "update": CAN_UPDATE}
    if "check" in request.query:
        async with ClientSession(timeout=ClientTimeout(total=15)) as session:
            found["newest"] = dict(zip(NEWEST, await asyncio.gather(*(newest(session, *x) for x in NEWEST.values()))))
    return web.json_response(found)


CAN_UPDATE = os.name == "nt" and schutz.STARTED_HERE
update = unbroken(erneuern.load)


@PromptServer.instance.routes.post("/mAIndory/update")
async def post_update(request):
    """Puts the newest version over this one; it counts after the restart, which the page asks for."""
    if not CAN_UPDATE or schutz.busy:
        return web.json_response({"error": "Es läuft noch ein Auftrag. Versuche es danach noch einmal."}, status=409)
    try:
        await asyncio.to_thread(update, f"https://github.com/LuckyTriple7/mAIndory/archive/refs/heads/{BRANCH}.zip", HOME)
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as err:
        print("Update:", err)
        return web.json_response({"error": "Das Update hat nicht geklappt. Der Grund steht im Protokoll: Rechtsklick auf das Symbol neben der Uhr, „Protokoll anzeigen“."}, status=500)
    schutz.updated = True
    return web.json_response({})


# Sharing over a SkySend server is optional: without an address in mAIndory.ini the page does not offer it
SKYSEND = os.environ.get("MAINDORY_SKYSEND", "")
sharing = None  # the running upload


def skysend():
    """The SkySend program, which encrypts and uploads, or None. Its installer uses this folder."""
    path = os.path.expanduser(r"~\.skysend\bin\skysend.exe")
    return path if os.path.isfile(path) else shutil.which("skysend")


def stop_sharing():
    if sharing and sharing.poll() is None:
        sharing.kill()


# Readable copies of an upload during which the program was ended by force
LEFT = "mAIndory-teilen-"
for path in glob.glob(os.path.join(glob.escape(tempfile.gettempdir()), LEFT + "*")):
    shutil.rmtree(path, ignore_errors=True)


@unbroken
def share(names, password, expires, downloads, keep):
    """Uploads pictures and returns what SkySend prints: its result, or its error. Without a valid login it opens the browser and waits."""
    global sharing
    files = [picture_path(name) for name in names]
    if not all(files):
        raise LookupError
    with tempfile.TemporaryDirectory(prefix=LEFT) as folder:
        for number, path in enumerate(files):
            if not keep or key_id(path):
                os.mkdir(os.path.join(folder, str(number)))  # a.png and a.jpg would both become a.png
                if keep:
                    files[number] = os.path.join(folder, str(number), os.path.basename(path))
                    with open(files[number], "wb") as file:
                        file.write(tresor.read(path))
                else:
                    files[number] = os.path.join(folder, str(number), os.path.splitext(os.path.basename(path))[0] + ".png")
                    clean_copy(path, files[number], clear=True)
        stop_sharing()  # one that still waits for a login nobody finished
        # shortcut: other programs of this Windows user can read the password while the upload runs, until SkySend takes it another way
        job = sharing = subprocess.Popen([skysend(), "upload", *files, "--json", "--server", SKYSEND, f"--password={password}", "--expires", f"{expires}s", "--downloads", str(downloads)],
                                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace",
                                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            out, err = job.communicate(timeout=1800)
        except subprocess.TimeoutExpired:
            job.kill()
            job.communicate()
            return {"error": "timeout"}
    for line in reversed((err if job.returncode else out).splitlines()):
        try:
            found = json.loads(line)
        except ValueError:
            continue  # the login writes plain text
        if isinstance(found, dict):
            return {"url": found["url"]} if "url" in found else {"error": str(found.get("error", ""))}
    return {"error": ""}


@PromptServer.instance.routes.get("/mAIndory/share")
async def get_share(request):
    if "options" not in request.query:
        return web.json_response({"server": SKYSEND})
    try:
        async with ClientSession(timeout=ClientTimeout(total=15)) as session, session.get(f"{SKYSEND}/api/config") as answer:
            answer.raise_for_status()
            found = await answer.json()
        return web.json_response({"installed": bool(skysend()), "expires": [int(x) for x in found["fileExpireOptions"]], "expire": int(found["fileDefaultExpire"]),
                                  "downloads": [int(x) for x in found["fileDownloadOptions"]], "download": int(found["fileDefaultDownload"])})
    except (ClientError, OSError, ValueError, KeyError, TypeError):
        return web.json_response({}, status=502)


@PromptServer.instance.routes.post("/mAIndory/share")
async def post_share(request):
    data = await request.json()
    names, password, expires, downloads = (data.get(x) for x in ("names", "password", "expires", "downloads"))
    if not (SKYSEND and isinstance(names, list) and 0 < len(names) <= 100 and isinstance(password, str) and 8 <= len(password) <= 200 and password.isprintable()
            and type(expires) is int and type(downloads) is int):
        return web.json_response({}, status=400)
    if not skysend():
        return web.json_response({}, status=410)
    try:
        found = await asyncio.to_thread(share, names, password, expires, downloads, data.get("keep") is True)
    except LookupError:
        return web.json_response({}, status=404)
    except (OSError, TresorError):
        return web.json_response({}, status=500)
    return web.json_response(found, status=502 if "error" in found else 200)


@PromptServer.instance.routes.delete("/mAIndory/share")
async def delete_share(request):
    stop_sharing()
    return web.json_response({})


psutil.cpu_percent()  # the first call only starts the measurement


@PromptServer.instance.routes.get("/mAIndory/load")
async def get_load(request):
    # psutil measures per thread since that thread's last call, so not in the changing worker threads
    return web.json_response({"cpu": psutil.cpu_percent(), "cpu_temp": board_temperature(), "boost": os.name == "nt", **await asyncio.to_thread(load)})


@PromptServer.instance.routes.get("/mAIndory/programs")
async def get_programs(request):
    return web.json_response(await asyncio.to_thread(prozesse.usage))


@PromptServer.instance.routes.post("/mAIndory/boost")
async def post_boost(request):
    """The page asks while a picture is made, if its tick is set."""
    return web.json_response({"freed": await asyncio.to_thread(prozesse.boost)})


@PromptServer.instance.routes.post("/mAIndory/programs")
async def post_programs(request):
    """Moves the memory of a program into the page file."""
    return web.json_response({"freed": await asyncio.to_thread(prozesse.empty_program, str((await request.json()).get("name")))})


def processor():
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    with open("/proc/cpuinfo", encoding="utf-8") as file:
        return next((line.split(":", 1)[1].strip() for line in file if line.startswith("model name")), "")


def hardware():
    try:
        cpu = processor()
    except OSError:
        cpu = ""
    try:
        system = f"Windows {platform.release()}, Version {platform.version()}" if os.name == "nt" else f"{platform.freedesktop_os_release()['PRETTY_NAME']}, Kernel {platform.release()}"
    except (OSError, KeyError):
        system = platform.platform()
    # PyTorch knows an AMD card too, but not its driver
    gpus = nvidia("name", "memory.total", "driver_version") or [[torch.cuda.get_device_name(i), torch.cuda.get_device_properties(i).total_memory // 2**20, ""] for i in range(torch.cuda.device_count())]
    return {"gpus": gpus, "cpu": cpu, "cores": [psutil.cpu_count(logical=False), psutil.cpu_count()], "ram": psutil.virtual_memory().total,
            "system": system, "comfy": COMFY, "python": platform.python_version(), "torch": torch.__version__.split("+")[0], "cuda": torch.version.cuda}


def measure(folders, seen):
    """Bytes and number of the files below these folders, without the folders already seen."""
    size, count, waiting = 0, 0, list(folders)
    while waiting:
        folder = os.path.realpath(waiting.pop())
        if folder in seen:
            continue
        seen.add(folder)
        try:
            entries = list(os.scandir(folder))
        except OSError:
            continue  # missing or locked
        for entry in entries:
            try:
                if entry.is_dir():
                    waiting.append(entry.path)
                else:
                    size, count = size + entry.stat().st_size, count + 1
            except OSError:
                pass  # gone in the meantime, or a link to nowhere
    return [size, count]


def space():
    """What the folders of mAIndory take up, and how full their drives are."""
    def paths(*names):
        return [path for name in names for path in folder_paths.get_folder_paths(name)]
    pictures, home = folder_paths.get_output_directory(), os.path.dirname(folder_paths.base_path)
    # Each folder counts once, for the first group that has it, so the narrow ones come first
    groups = {
        "loras": paths("loras"),
        "models": paths("checkpoints", "diffusion_models"),
        "encoders": paths("text_encoders", "vae"),
        "others": [folder_paths.models_dir, *paths(*(x for x in folder_paths.folder_names_and_paths if x != "custom_nodes"))],
        "training": [os.path.join(pictures, "Training")],
        **({"archive": [schutz.ARCHIVE]} if schutz.ARCHIVE else {}),
        "pictures": [pictures],
        "uploads": [folder_paths.get_input_directory(), folder_paths.get_temp_directory()],
        "program": [folder_paths.base_path, *([sys.prefix] if sys.prefix.startswith(home + os.sep) else [])],  # a Python from elsewhere belongs to the computer
    }
    seen, drives = set(), {}
    for folder in (x for group in groups.values() for x in group):
        if os.path.isdir(folder) and (device := os.stat(folder).st_dev) not in drives:
            usage, place = shutil.disk_usage(folder), os.path.realpath(folder)
            while not os.path.ismount(place):
                place = os.path.dirname(place)
            drives[device] = {"name": place, "free": usage.free, "total": usage.total}
    return {"groups": {name: measure(folders, seen) for name, folders in groups.items()}, "drives": list(drives.values())}


@PromptServer.instance.routes.get("/mAIndory/system")
async def get_system(request):
    return web.json_response(await asyncio.to_thread(hardware))


@PromptServer.instance.routes.get("/mAIndory/space")
async def get_space(request):
    return web.json_response(await asyncio.to_thread(space))


# When the graphics memory runs out, ComfyUI's only working thread can die while its server lives on: the job then
# "runs" forever and nothing can be started any more. The driver error sticks to the process, so only a new one helps;
# start.ps1 starts it on this exit code.
RESTART = 75
report_thread = threading.excepthook


def end(error):
    try:
        cards = nvidia("name", "driver_version", "memory.used", "memory.total", "temperature.gpu", "utilization.gpu") or [[f"{k} {v}" for k, v in (prozesse.card() or {}).items()]]
        absturz.write(os.path.join(HOME, "absturz.txt"), error, PromptServer.instance.last_node_id, errors.last, cards)
    except Exception as err:  # starting again matters more
        print("absturz.txt:", err)
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(RESTART)


def end_without_worker(crash):
    report_thread(crash)
    if crash.thread and "prompt_worker" in crash.thread.name:
        end(crash.exc_value)


def end_without_card():
    """If the driver error sticks, ComfyUI's next clean-up aborts the whole process, too hard for the hook above. So it ends here, in order."""
    try:
        torch.cuda.synchronize()
    except RuntimeError as err:
        end(err)


threading.excepthook = end_without_worker
errors = absturz.Errors(lambda: PromptServer.instance.last_node_id, end_without_card)
logging.getLogger().addHandler(errors)
logging.getLogger("asyncio").addFilter(absturz.matters)


async def always_fresh(request, response):
    # Without this a browser may show an old page after an update
    if request.path.startswith("/extensions/mAIndory/"):
        response.headers["Cache-Control"] = "no-cache"

PromptServer.instance.app.on_response_prepare.append(always_fresh)
