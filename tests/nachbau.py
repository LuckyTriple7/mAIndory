"""mAIndory in a browser with a ComfyUI that only pretends: it stores the node graph of every job in a small PNG."""
import base64
import json
import re
import struct
import zlib
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[1] / "app" / "mAIndory"
CODE = "ABCD-EFGH-JKMN-PQRS-TVWX-YZ01-2345"
SITE = "http://127.0.0.1:8999"
KREA, FLUX, ZIMAGE, CHROMA, SDXL = ("krea2_turbo_nvfp4.safetensors", "flux3_klein_fp8_scaled.safetensors", "z_image_turbo_nvfp4.safetensors",
                                    "Chroma1-HD-fp8mixed.safetensors", "sd_xl_base_1.0.safetensors")
KLEIN, ANIMA = "flux-2-klein-4b-fp8.safetensors", "anima-turbo-v1.2.safetensors"
QWEN, REBUILT = "umbau_qwen.safetensors", "umbau_krea.safetensors"
FAMILIES = {KREA: "krea2", FLUX: "flux3", KLEIN: "flux2klein", ANIMA: "anima", ZIMAGE: "zimage", CHROMA: "chroma", SDXL: "SDXL", QWEN: "qwen21", REBUILT: "krea2"}
POSE_LORA = "krea2_turbo_openpose_controlnet.safetensors"
LORAS = {"stil.safetensors": "krea2", "zweite.safetensors": "krea2", "alt.safetensors": "SDXL", "krea2_identity_edit_v2_r128.safetensors": "krea2", "krea2_general_edit_v2_r128.safetensors": "krea2", "krea2_anypaint_rank32.safetensors": "krea2", POSE_LORA: "krea2"}
# node: (field, files)
FILM = (Path(__file__).parent / "film.mp4").read_bytes()  # 64 x 96, half a second
GEMMA = "gemma4_e4b_it_int8_convrot.safetensors"
OPTIONS = {
    "LoraLoaderModelOnly": ("lora_name", list(LORAS)),
    "UNETLoader": ("unet_name", [KREA, FLUX, KLEIN, ANIMA, ZIMAGE, CHROMA, "seedvr2_3b_int8_convrot.safetensors", "rt_detr_v4-x-hgnet_fp16.safetensors", "wan2.2_ti2v_5B_fp16.safetensors"]),
    "CLIPLoader": ("clip_name", ["qwen3vl_4b_fp8_scaled.safetensors", GEMMA, GEMMA.replace("e4b_it", "12b"), "umt5_xxl_fp8_e4m3fn_scaled.safetensors"]),
    "VAELoader": ("vae_name", ["seedvr2_ema_vae_fp16.safetensors", "wan2.2_vae.safetensors"]),
    "CheckpointLoaderSimple": ("ckpt_name", [SDXL, "sam3.1_multiplex_fp16.safetensors", "sdpose_wholebody_fp16.safetensors"]),
    "LoadBackgroundRemovalModel": ("bg_removal_name", ["birefnet.safetensors"]),
}


def png(width=64, height=64, graph=None, white=False, spot=None):
    """spot: a white rectangle on black as x, y, width, height"""
    def part(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    text = part(b"tEXt", b"prompt\0" + json.dumps(graph).encode()) if graph else b""
    return (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + text
            + part(b"IDAT", zlib.compress(b"".join(b"\0" + (b"\0\0\0" * spot[0] + b"\xff\xff\xff" * spot[2] + b"\0\0\0" * (width - spot[0] - spot[2]) if y in range(spot[1], spot[1] + spot[3]) else b"\0\0\0" * width) for y in range(height)) if spot
                   else (b"\0" + (b"\xff\xff\xff" if white else b"\x50\x80\xb0") * width) * height)) + part(b"IEND", b""))


def file(name, content):
    return {"name": name, "mimeType": "image/png", "buffer": content}


# What ComfyUI sends with --offline: the page may not ask any other address
OFFLINE = "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self'; connect-src 'self' data: blob:; frame-src 'self'; object-src 'self';"


class Maindory:
    def __init__(self, page, missing):
        self.page, self.missing = page, missing
        self.jobs, self.left, self.pictures, self.stored, self.uploads, self.errors = [], [], {}, {}, {}, []
        self.deleted, self.posts = [], []
        self.films = {}  # name of a video: its graph
        self.file_status = 200  # answer when a model or LoRA is deleted
        self.gpus, self.space_status = [["Testkarte", "8151", "621.47"]], 200
        self.spoken = ""  # what the language model says
        self.version = {}  # what GitHub knows, and whether a click installs it
        self.failure = None  # what the next job reports instead of a picture
        self.settings = {"Bilder": "D:\\Bilder", "Modelle": "D:\\Modelle", "Archiv": "", "SkySend": "", "Branch": "", "Turbo": "", "GemmaTurbo": ""}
        self.vault = {"on": False, "ready": False, "has_key": False, "encrypted": 0, "total": 3, "missing": False, "password": False,
                      "job": {"running": False, "encrypt": True, "done": 0, "total": 0, "failed": 0, "error": ""}}
        self.password = ""
        self.archive = None  # name: file, as soon as there is an archive
        self.archive_error = ""
        self.restart, self.choose, self.chosen = False, True, ""  # chosen: the folder someone picks in the window of Windows
        self.boosts = []
        self.load = {"cpu": 5, "cpu_temp": 40, "ram": [1, 2]}
        self.programs = {"used": 10 * 2**30, "total": 20 * 2**30, "programs": [["mAIndory", 1, 2**31, 1.5, False], ["browser.exe", 12, 5 * 2**30, 0.25, True], ["Zip.exe", 1, 2**20, 30, False]], "others": {"graphics": 2**30, "rest": 2**31}}
        self.shut = False  # asks for the password first, as after a start
        self.storage = {"second": "", "places": {"loras": {}, "models": {}}}
        self.moves = []  # what the next questions about a moving file are answered with
        self.pages = {}  # what a model page says: address -> its texts, or a status
        self.source = {}  # what Civitai says about a file: (answer, status)
        self.found = png(white=True)  # what searching a picture or a preview gives
        self.running = False  # jobs never finish while this is set
        self.options = []  # how ComfyUI was started
        self.scores = []  # how much the next pictures look like AI

    def answer(self, route):
        request, url = route.request, urlsplit(route.request.url)
        path, query = unquote(url.path), {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}

        def reply(data, status=200):
            route.fulfill(status=status, json=data)
        if url.scheme == "blob":
            return route.continue_()
        if path.startswith("/api/"):
            path = path.removeprefix("/api")
        elif not path.startswith(("/extensions/", "/internal/")) and path != "/favicon.ico":
            self.errors.append(f"address without /api: {request.method} {path}")  # ComfyUI is going to remove these
        if path == "/mAIndory/unlock":
            if self.password and request.post_data_json.get("password") != self.password:
                return reply({"error": "Das Passwort stimmt nicht."}, 400)
            self.shut = False
            return reply({})
        if path == "/extensions/mAIndory/sprache.js":  # also while it is locked
            return route.fulfill(path=APP / "web" / "sprache.js", content_type="text/javascript; charset=utf-8")
        if self.shut and not path.endswith(".html"):
            return route.fulfill(status=423, body="mAIndory ist gesperrt. Lade die Seite neu und gib dein Passwort ein.", content_type="text/plain; charset=utf-8")
        if path == "/extensions/mAIndory/index.html":
            return route.fulfill(path=APP / "web" / ("gesperrt.html" if self.shut else "index.html"), headers={"content-type": "text/html; charset=utf-8", "content-security-policy": OFFLINE})
        if path == "/extensions/mAIndory/editor.html":
            return route.fulfill(path=APP / "web" / "editor.html", headers={"content-type": "text/html; charset=utf-8", "content-security-policy": OFFLINE})
        if path == "/extensions/mAIndory/listen.js":
            return route.fulfill(path=APP / "web" / "listen.js", content_type="text/javascript; charset=utf-8")
        if path == "/extensions/mAIndory/logo.webp":
            return route.fulfill(path=APP / "web" / "logo.webp", content_type="image/webp")
        if path in ("/extensions/mAIndory/szenen.json", "/extensions/mAIndory/charaktere.json", "/extensions/mAIndory/karten.json"):
            return route.fulfill(path=APP / "web" / path.rsplit("/", 1)[1], content_type="application/json")
        if path == "/mAIndory/families":
            return reply({"loras": {k: [v, True, "dat1" if k == "zweite.safetensors" else ""] for k, v in LORAS.items() if k not in self.missing},
                          "models": {k: [v, False, ""] for k, v in FAMILIES.items() if k not in self.missing}, **self.storage})
        if path == "/mAIndory/load":
            return reply(self.load)
        if path == "/mAIndory/boost":
            self.posts.append(("boost", None))
            return reply({"freed": self.boosts.pop(0) if self.boosts else None})
        if path == "/mAIndory/programs":
            if request.method == "POST":
                self.posts.append(("programs", request.post_data_json))
                return reply({"freed": 3 * 2**30})
            return reply(self.programs)
        if path == "/mAIndory/detect":
            if request.method == "GET":
                return reply({"ready": "ai_detection" not in self.missing})
            self.posts.append((path, len(request.post_data_buffer)))
            return reply({"score": self.scores.pop(0)}) if self.scores else reply({"error": "Das ist kein Bild als PNG, JPG oder WebP."}, 400)
        if path == "/mAIndory/changed":
            if request.method == "GET":
                return reply({"ready": "trufor" not in self.missing})
            return reply({"picture": "data:image/png;base64," + base64.b64encode(png()).decode()})
        if path == "/mAIndory/system":
            return reply({"gpus": self.gpus, "cpu": "Testprozessor", "cores": [8, 16], "ram": 32 * 2**30, "system": "Windows 11", "comfy": "0.50.0", "python": "3.13.1", "torch": "2.14.1", "cuda": "13.0"})
        if path == "/mAIndory/space":
            names = ("loras", "models", "encoders", "others", "training", "pictures", "uploads", "program")
            return reply({"groups": {x: [2**29 * i, i] for i, x in enumerate(names)}, "drives": [{"name": "D:\\", "free": 2**30, "total": 2**31}]}, self.space_status)
        if path == "/mAIndory/version":
            return reply({"comfy": "0.50.0", "branch": "dev", **self.version})
        if path == "/mAIndory/share":
            return reply({"server": ""})
        if path in ("/mAIndory/settings", "/mAIndory/vault", "/mAIndory/password", "/mAIndory/restart", "/mAIndory/update", "/mAIndory/reveal", "/mAIndory/folder"):
            return self.behind_the_cog(path.rsplit("/", 1)[1], request, query, reply)
        if path == "/mAIndory/key":
            return reply({"on": self.vault["on"], "key": "ab" * 32 if self.vault["ready"] else ""})
        if path == "/mAIndory/page":
            page = self.pages.get(request.post_data_json["url"], 404)
            return reply({}, page) if isinstance(page, int) else reply({"texts": page})
        if path == "/mAIndory/source":
            self.posts.append(("source", request.post_data_json))
            return reply(*self.source.get(request.post_data_json["name"], ({"sha256": "00"}, 404)))
        if path == "/mAIndory/training":
            self.posts.append(("training", request.post_data_json))
            return reply({"folder": "D:\\Bilder\\Training\\x"})
        if path == "/mAIndory/delete":
            name = request.post_data_json["name"]
            self.deleted.append(name)
            return reply({}, 200 if self.pictures.pop(name, None) or (self.archive or {}).pop(name, None) else 404)
        if path == "/mAIndory/archive":
            if request.method == "GET" and "names" not in query:
                return reply({"on": self.archive is not None})
            self.posts.append(("archive", request.post_data_json if request.method == "POST" else "names"))
            if self.archive_error:
                return reply({"error": self.archive_error}, 500)
            if request.method == "GET":
                return reply({"names": list(reversed(self.archive))})
            name, back = request.post_data_json["name"], request.post_data_json["back"]
            source, target = (self.archive, self.pictures) if back else (self.pictures, self.archive)
            if name in source:
                target[name] = source.pop(name)
            return reply({}, 200 if name in target else 410)
        if path == "/mAIndory/closed":
            return reply({})
        if path == "/mAIndory/import":
            name, number = query["name"], 1
            while name in self.pictures:  # never over another one, as in schutz.py
                number += 1
                name = f" ({number}).".join(query["name"].rsplit(".", 1))
            self.pictures[name] = request.post_data_buffer
            return reply({"name": name})
        if path == "/mAIndory/comment":
            sent = request.post_data_json
            self.posts.append(("comment", sent))
            if self.file_status == 200:
                chunk = b"iTXtComment\0\0\0\0\0" + sent["text"].encode()
                old = self.pictures[sent["name"]]
                self.pictures[sent["name"]] = old[:33] + struct.pack(">I", len(chunk) - 4) + chunk + struct.pack(">I", zlib.crc32(chunk)) + old[33:]
            return reply({}, self.file_status)
        if path == "/mAIndory/drop-loras":
            self.posts.append(("drop-loras", request.post_data_json))
            if self.file_status == 200:
                self.pictures[request.post_data_json["name"]] = self.found
            return reply({}, self.file_status)
        if path == "/mAIndory/move":
            if request.method == "GET":
                return reply(self.moves.pop(0))
            self.posts.append(("move", request.post_data_json))
            return reply({})
        if path == "/mAIndory/delete-file":
            self.posts.append(("delete-file", request.post_data_json))
            return reply({}, self.file_status)
        if path == "/object_info/ConditioningKrea2Rebalance":
            return reply({"ConditioningKrea2Rebalance": {}})
        if path.removeprefix("/object_info/") in ("Krea2TwoCharacterComposer", "RBG_Smart_Seed_Variance", "Krea2EfficientEdit", "Krea2AnyPaintPrepare", "Ideogram46Snapback"):
            node = path.rsplit("/", 1)[1]
            return reply({} if node in self.missing else {node: {}})
        if path == "/object_info/KSampler":
            lists = {"sampler_name": [["euler", "er_sde", "res_multistep", "dpmpp_2m"]], "scheduler": [["simple", "karras", "beta"]]}
            return reply({"KSampler": {"input": {"required": lists}}})
        if path.startswith("/object_info/"):
            node = path.rsplit("/", 1)[1]
            field, names = OPTIONS[node]
            return reply({node: {"input": {"required": {field: [[x for x in names if x not in self.missing]]}}}})
        if path.startswith("/userdata/"):
            if request.method == "POST":
                self.stored[path] = request.post_data_json
                return reply({})
            if request.method == "DELETE":
                return route.fulfill(status=204 if self.stored.pop(path, None) else 404)
            return reply(self.stored.get(path, {}), 200 if path in self.stored else 404)
        if path == "/upload/image":
            body = request.post_data_buffer
            name = re.search(rb'filename="([^"]+)"', body)[1].decode()
            self.uploads[name] = body[body.index(b"\r\n\r\n") + 4:]
            return reply({"name": name})
        if path == "/system_stats":
            return reply({"system": {"argv": ["main.py", *self.options]}})
        if path == "/prompt":
            self.jobs.append(request.post_data_json["prompt"])
            self.left.append(request.post_data_json["extra_data"]["mAIndory_left"])
            return reply({"prompt_id": str(len(self.jobs) - 1)})
        if path.startswith("/history/"):
            return reply(self.history(path.rsplit("/", 1)[1]))
        if path == "/queue" and request.method == "GET":
            return reply({"queue_running": [[0, str(len(self.jobs) - 1)]] if self.running else [], "queue_pending": []})
        if path in ("/queue", "/interrupt", "/free", "/history"):
            self.posts.append((path, request.post_data_json))
            return route.fulfill(body="")
        if path == "/internal/files/output":
            return reply([f"{x} [output]" for x in reversed(self.pictures)])
        if path == "/view":
            found = {**(self.archive or {}), **self.pictures}.get(query["filename"]) if query.get("type") == "output" else self.found
            if found == FILM:
                return route.fulfill(body=png(64, 96), content_type="image/png") if "small" in query else route.fulfill(body=found, content_type="video/mp4")
            return route.fulfill(body=found, headers={"content-type": "image/png", "last-modified": "Sun, 27 Dec 2026 11:05:00 GMT"}) if found else route.fulfill(status=404)
        if path == "/mAIndory/heads":  # the whole file does as well; the time as in /view
            known = {**(self.archive or {}), **self.pictures}
            return reply({x: [1798369500, base64.b64encode(png(graph=self.films.get(x)) if known[x] == FILM else known[x]).decode()] for x in request.post_data_json if x in known})
        if path.endswith((".json", ".js", ".ico")):
            return route.fulfill(status=404)
        self.errors.append(f"unknown address: {request.method} {path}")
        route.fulfill(status=404)

    def behind_the_cog(self, what, request, query, reply):
        """Like schutz.py, which echt.py tests with the real program."""
        vault, job = self.vault, self.vault["job"]
        if request.method == "GET":
            if what == "settings":
                return reply({**self.settings, "own": "C:\\mAIndory\\ComfyUI\\models", "restart": self.restart, "choose": self.choose})
            if "job" in query and job["running"]:
                job["done"] += 1
                if job["done"] >= job["total"]:
                    job["running"], vault["encrypted"] = False, vault["total"] if job["encrypt"] else 0
            return reply(job if "job" in query else vault)
        data = request.post_data_json
        self.posts.append((what, data))
        if what == "settings":
            if data["Bilder"] == "falsch":
                return reply({"error": "Diesen Ordner gibt es nicht."}, 400)
            self.restart = self.restart or any(data[x] != (self.settings[x] or {"Branch": "main", "Turbo": "aus", "GemmaTurbo": "aus"}.get(x, "")) for x in ("Bilder", "Modelle", "SkySend", "Branch", "Turbo", "GemmaTurbo"))
            if data["Archiv"] != self.settings["Archiv"]:
                self.archive = {} if data["Archiv"] else None
            self.settings = data
            return reply({"restart": self.restart})
        elif what == "folder":
            return reply({"path": self.chosen}) if self.chosen is not None else reply({"error": "Das Ordnerfenster ist schon offen."}, 409)
        elif what == "restart":
            if self.running:
                return reply({"error": "Es läuft noch ein Auftrag. Versuche es danach noch einmal."}, 409)
            self.restart = False
        elif what == "update":
            if self.failure:
                return reply({"error": self.failure}, 500)
            self.restart = True
        elif what == "password":
            if data["old"] != self.password:
                return reply({"error": "Das bisherige Passwort stimmt nicht."}, 400)
            self.password, vault["password"] = data["new"], bool(data["new"])
        elif what == "reveal":
            if "password" not in data:
                return reply({"password": bool(self.password)})
            if data["password"] != self.password:
                return reply({"error": "Das Passwort stimmt nicht."}, 400)
        elif what == "vault":
            action = data["action"]
            if action in ("create", "code"):
                if action == "code" and data.get("password", "") != self.password:
                    return reply({"error": "Das Passwort stimmt nicht."}, 400)
                vault["has_key"] = vault["ready"] = True
                return reply({"code": CODE})
            if action == "recover":
                if data["code"] != CODE:
                    return reply({"error": "Da ist ein Tippfehler im Schlüssel."}, 400)
                vault["missing"] = False
            if action in ("on", "off", "encrypt", "decrypt"):
                vault["on"] = action in ("on", "encrypt")
            if action in ("encrypt", "decrypt"):
                job.update(running=True, encrypt=action == "encrypt", done=0, total=vault["total"])
            if action == "stop":
                job["running"], vault["encrypted"] = False, 1
        return reply({})

    def history(self, number):
        if self.running or self.failure == "gone":
            return {}
        if self.failure:
            return {number: {"outputs": {}, "status": {"messages": [["execution_error", {"exception_message": self.failure, "exception_type": "torch.OutOfMemoryError"}]]}}}
        graph = self.jobs[int(number)]
        save = graph["save"]
        if save["class_type"] == "PreviewAny":
            return {number: {"outputs": {"save": {"text": [self.spoken]}}}}
        if save["class_type"] == "PreviewImage":
            return {number: {"outputs": {"save": {"images": [{"filename": f"probe{number}.png", "subfolder": "", "type": "temp"}]}}}}
        name = f"{save['inputs']['filename_prefix']}_{int(number):05}_.png"
        if save["class_type"] == "SaveVideo":
            name = name.replace(".png", ".mp4")
            self.pictures[name], self.films[name] = FILM, graph
            return {number: {"outputs": {"save": {"images": [{"filename": name, "subfolder": "", "type": "output"}], "animated": [True]}}}}
        size = graph.get("latent", {}).get("inputs", {})
        self.pictures.setdefault(name, png(size.get("width", 64), size.get("height", 64), graph))
        return {number: {"outputs": {"save": {"images": [{"filename": name, "subfolder": "", "type": "output"}]}}}}

    def open(self):
        self.page.goto(f"{SITE}/extensions/mAIndory/index.html")
        self.ready()

    def ready(self):
        self.page.wait_for_function("document.querySelectorAll('.lora').length")
        self.page.evaluate("lorasReady")
        self.page.evaluate("samplersReady")
        self.page.wait_for_selector("#splash", state="hidden")
        self.page.evaluate("$('filterMore').click()")  # folded for people, open for the tests

    def clear(self):
        self.page.click("#clear")
        self.ready()

    def create(self, text=None, button="#go", jobs=1):
        """Starts the form and returns the graphs of the jobs it made."""
        before = len(self.jobs)
        if text:
            self.page.fill("#scene", text)
        self.page.evaluate("document.querySelector('#status').textContent = ''")
        self.page.click(button)
        self.page.wait_for_function("!working && document.querySelector('#status').textContent")
        made = self.jobs[before:]
        assert len(made) == jobs, f"{len(made)} jobs instead of {jobs}: {self.text('#status')}"
        return made

    def gallery(self, picture=None):
        """Opens "Meine Bilder" again, so it reads the folder; with a name also the large view."""
        self.page.evaluate("document.querySelector('#gallery').open = false")
        self.page.wait_for_function("!document.querySelector('#thumbs').children.length")
        self.page.evaluate("document.querySelector('#gallery').open = true")
        self.page.wait_for_function(f"document.querySelectorAll('#thumbs > div').length === {len(self.pictures)}")
        if picture:
            self.page.click(f'#thumbs > div[data-name="{picture}"] .open')
            self.page.wait_for_selector("#reuseBox:not([hidden])")

    def text(self, where):
        return self.page.text_content(where)

    def value(self, where):
        return self.page.input_value(where)

    def wait_text(self, where, words):
        self.page.wait_for_function("([where, words]) => document.querySelector(where).textContent.includes(words)", arg=[where, words])

    def shown(self):
        return [x.get_attribute("data-name") for x in self.page.query_selector_all("#thumbs > div") if x.is_visible()]


@contextmanager
def maindory(missing=(), width=1500, locale="de-DE"):
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_context(viewport={"width": width, "height": 900}, locale=locale).new_page()
        page.set_default_timeout(8000)
        k = Maindory(page, missing)
        # The page asks every 1.5 s for the result; here it is there at once
        page.add_init_script("const realTimeout = setTimeout; window.setTimeout = (f, ms, ...x) => realTimeout(f, ms === 1500 ? 50 : ms, ...x);")
        page.on("pageerror", lambda e: k.errors.append(str(e)))
        page.on("dialog", lambda d: d.accept())
        page.route("**/*", k.answer)
        page.route_web_socket("**/ws*", lambda ws: None)
        k.open()
        yield k
        assert not k.errors, k.errors
        browser.close()
