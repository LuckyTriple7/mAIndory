"""Makes a Krea 2 LoRA from fal.ai usable in ComfyUI, only the names of its parts change. Can also leave out the parts that read the prompt.
Started by "LoRA umwandeln.cmd"."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))  # -I leaves it out
from family import detect

OLD, NEW = "base_model.model.", "diffusion_model."
TEXT = (NEW + "txtfusion.", NEW + "txtmlp.")  # these read the prompt; trained too strongly, they drown it


class Problem(Exception):
    """Carries a text for people."""


def read(source):
    """The header of a whole file, and where its data begins."""
    with open(source, "rb") as f:
        try:
            size = int.from_bytes(f.read(8), "little")
            if size > 50_000_000:
                raise ValueError
            header = json.loads(f.read(size))
            end = 8 + size + max(x["data_offsets"][1] for name, x in header.items() if name != "__metadata__")
        except (ValueError, TypeError, KeyError, IndexError, AttributeError):
            raise Problem("Das ist keine lesbare .safetensors-Datei. Von fal.ai brauchst du die Datei mit dieser Endung, nicht die .json.") from None
    if source.stat().st_size != end:
        raise Problem("Die Datei ist unvollständig. Lade sie bitte noch einmal herunter.")
    return header, 8 + size


def parts(header):
    return [name for name in header if name != "__metadata__"]


def fits(header):
    """Whether ComfyUI knows the names of a Krea 2 LoRA already."""
    return detect(header) == ("krea2", True) and all(name.startswith(NEW) for name in parts(header))


def write(source, start, names, target):
    """Writes a copy with the parts in names, a dict of old and new names; the source stays and nothing is ever overwritten."""
    if target.exists():
        raise Problem(f"„{target.name}“ gibt es im Ordner loras schon. Nimm bitte einen anderen Namen.")
    old, _ = read(source)
    kept, new, at = sorted(names, key=lambda name: old[name]["data_offsets"]), {}, 0
    if "__metadata__" in old:
        new["__metadata__"] = old["__metadata__"]
    for name in kept:
        a, b = old[name]["data_offsets"]
        new[names[name]] = {**old[name], "data_offsets": [at, at + b - a]}  # no gaps are allowed
        at += b - a
    text = json.dumps(new, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 8)
    part = target.with_name(target.name + ".part")
    try:
        with open(source, "rb") as f, open(part, "wb") as out:
            out.write(len(text).to_bytes(8, "little") + text)
            for name in kept:
                a, b = old[name]["data_offsets"]
                f.seek(start + a)
                out.write(f.read(b - a))
        os.rename(part, target)  # on Windows this fails if the name was taken meanwhile
    finally:
        part.unlink(missing_ok=True)


def convert(source, target):
    header, start = read(source)
    if all(name.startswith(NEW) for name in parts(header)):
        raise Problem("Diese Datei passt schon. Kopiere sie einfach in den Ordner loras.")
    if detect(header) != ("krea2", True) or not all(name.startswith(OLD) for name in parts(header)):
        raise Problem("Das ist keine Krea-2-LoRA von fal.ai. Andere Dateien kann dieses Programm nicht umwandeln.")
    write(source, start, {name: name.replace(OLD, NEW, 1) for name in parts(header)}, target)


def without_text(source, target):
    header, start = read(source)
    write(source, start, {name: name for name in parts(header) if not name.startswith(TEXT)}, target)


def text_share(source):
    """How strongly a LoRA changes the parts for the prompt, in percent of those for the picture; None if that cannot be told."""
    import numpy as np  # only needed here, and slow to load
    header, start = read(source)
    data, sums = np.memmap(source, np.uint8, "r"), {True: 0.0, False: 0.0}

    def load(name):
        x = header[name]
        a, b = x["data_offsets"]
        raw = data[start + a:start + b].tobytes()
        if x["dtype"] == "BF16":  # the upper half of a float32
            values = (np.frombuffer(raw, "<u2").astype("<u4") << 16).view("<f4")
        else:
            values = np.frombuffer(raw, {"F16": "<f2", "F32": "<f4"}[x["dtype"]])
        return values.reshape(x["shape"]).astype(np.float32)
    try:
        for name in parts(header):
            if not name.endswith(".lora_A.weight"):
                if not name.endswith((".lora_B.weight", ".alpha")):
                    return None
                continue
            layer = name.removesuffix(".lora_A.weight")
            down, up = load(name), load(layer + ".lora_B.weight")
            scale = float(load(layer + ".alpha").item()) / len(down) if layer + ".alpha" in header else 1
            sums[name.startswith(TEXT)] += scale ** 2 * float(np.sum((up.T @ up) * (down @ down.T)))  # the size of up @ down, without building it
    except (KeyError, ValueError):
        return None
    return round(100 * (sums[True] / sums[False]) ** .5) if sums[False] > 0 else None


def lora_folder(root):
    ini, models = root / "mAIndory.ini", None
    if ini.exists():
        models = re.findall(r"(?m)^[ \t]*Modelle[ \t]*=[ \t]*(\S.*)$", ini.read_text(encoding="utf-8-sig"))
    return Path(os.path.expandvars(models[-1].strip().strip('"')) if models else root / "ComfyUI" / "models") / "loras"


def offer_without_text(lora, folder):
    """A LoRA that ignores the prompt may work again without the parts that read it."""
    if not any(name.startswith(TEXT) for name in read(lora)[0]):
        return print("\nDiese LoRA hat keine Textteile, sie kann den Prompt also nicht auf diesem Weg stören.")
    share, target = text_share(lora), folder / f"{lora.stem}-ohne-Text.safetensors"
    print("\nTextteile: Sie verarbeiten den Prompt. Sind sie zu stark, beachtet die LoRA den Prompt kaum noch.")
    if share is not None:
        print(f"Stärke in dieser LoRA: {share} % des Bildteils. Fünf geprüfte LoRAs lagen bei 9 bis 41 %,\ndie mit 35 % beachtete den Prompt nicht. Sicher zeigt es nur ein Test mit Bildern.")
    if target.exists():
        return print(f"Eine Kopie ohne Textteile gibt es schon: {target}")
    print("Teste die LoRA zuerst so. Beachtet sie den Prompt nicht, kann eine Kopie ohne Textteile helfen.")
    if input("Diese Kopie jetzt zusätzlich anlegen? (j = ja, nur Enter = nein): ").strip().lower() in ("j", "ja"):
        without_text(lora, target)
        print(f"\nFertig: {target}\nKreuze in mAIndory immer nur eine der beiden an.")
    else:
        print("Keine Kopie angelegt. Das geht auch später: Zieh die LoRA aus dem Ordner loras noch einmal auf dieses Programm.")


def main(root, file=""):
    print("Macht eine Krea-2-LoRA von fal.ai für mAIndory passend und zeigt, wie stark ihre Textteile sind.\nDas Original bleibt unverändert.\n")
    source = Path(file or input("Zieh die .safetensors-Datei in dieses Fenster und drück Enter: ").strip().strip('"'))
    folder = lora_folder(Path(root))
    if not source.is_file():
        raise Problem(f"Diese Datei gibt es nicht: {source}")
    if not folder.is_dir():
        raise Problem(f"Der Ordner für LoRAs fehlt: {folder}")
    print(f"Datei: {source}")
    if fits(read(source)[0]):
        print("Diese LoRA passt schon, umwandeln ist nicht nötig." + ("" if source.resolve().parent.is_relative_to(folder.resolve()) else f" Kopiere sie in den Ordner {folder}"))
        return offer_without_text(source, folder)
    name = re.sub(r'[\\/:*?"<>|]', "", input(f"Name für die LoRA (nur Enter: {source.stem}): ")).strip(" .") or source.stem
    target = folder / (name.removesuffix(".safetensors") + ".safetensors")
    convert(source, target)
    print(f"\nFertig: {target}\nKlick in mAIndory auf „Zurücksetzen“, dann steht sie in der Liste der LoRAs.")
    offer_without_text(target, folder)


if __name__ == "__main__":
    try:
        main(*sys.argv[1:3])
    except (Problem, OSError) as e:
        sys.exit(f"\nNicht fertig geworden. {e}")
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nAbgebrochen.")
