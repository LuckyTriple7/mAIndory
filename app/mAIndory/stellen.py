"""Shows which spots of a photo were probably changed, with TruFor. Runs as a program of its own, on the processor:
python stellen.py <folder of TruFor> < photo > map.jpg

TruFor calls its modules "models" and "config", which would get in the way of ComfyUI, and this way its memory is free again afterwards.
"""
import glob
import os
import sys
from io import BytesIO

LIMIT = 1_100_000  # pixels, 10 seconds and 3 GB of memory; with twice as many it took twice as long and hit less often


class Settings(dict):
    __getattr__ = dict.__getitem__


def find(folders):
    """The first folder with the program and the weights of TruFor, both as unpacked from their ZIP files, or None."""
    return next((x for x in folders if source(x) and os.path.isfile(weights(x))), None)


def source(folder):
    return next(iter(glob.glob(os.path.join(glob.escape(folder), "TruFor-*", "test_docker", "src"))), None)


def weights(folder):
    return os.path.join(folder, "weights", "trufor.pth.tar")


def load(folder):
    from types import ModuleType

    import numpy as np
    import torch

    # The three things TruFor takes from timm; the first does nothing outside of a training
    layers = ModuleType("timm.models.layers")
    layers.DropPath, layers.to_2tuple, layers.trunc_normal_ = lambda _: torch.nn.Identity(), lambda x: x if isinstance(x, tuple) else (x, x), torch.nn.init.trunc_normal_
    sys.modules.update({"timm": ModuleType("timm"), "timm.models": ModuleType("timm.models"), "timm.models.layers": layers})
    sys.path.insert(0, source(folder))
    from models.cmx.builder_np_conf import myEncoderDecoder

    extra = Settings(BACKBONE="mit_b2", DECODER="MLPDecoder", DECODER_EMBED_DIM=512, PREPRC="imagenet", BN_EPS=.001, BN_MOMENTUM=.1, DETECTION="confpool", CONF=True)  # as in its trufor.yaml
    model = myEncoderDecoder(cfg=Settings(DATASET=Settings(NUM_CLASSES=2), MODEL=Settings(PRETRAINED="", MODS=("RGB", "NP++"), EXTRA=extra)))
    # The file also holds numbers of its training; only these kinds are let through, so nothing in it can run
    with torch.serialization.safe_globals([(np._core.multiarray.scalar, "numpy.core.multiarray.scalar"), np.dtype, type(np.dtype("float64"))]):
        model.load_state_dict(torch.load(weights(folder), map_location="cpu", weights_only=True)["state_dict"])
    return model.eval()


def judge(model, image):
    """For each pixel how probably it was changed, from 0 to 1."""
    import numpy as np
    import torch
    with torch.inference_mode():
        return model(torch.tensor(np.array(image).transpose(2, 0, 1), dtype=torch.float)[None] / 256)[0].softmax(1)[0, 1].numpy()


def show(folder, data):
    """The photo in grey with the changed spots in red, as a JPG."""
    from PIL import Image, ImageOps
    with Image.open(BytesIO(data)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
    shrink = (LIMIT / (image.width * image.height)) ** .5
    if shrink < 1:
        image = image.resize((round(image.width * shrink), round(image.height * shrink)), Image.LANCZOS)
    found, result = judge(load(folder), image), image.convert("L").convert("RGB")
    result.paste((255, 0, 0), (0, 0, *image.size), Image.fromarray((found * 200).astype("uint8")))
    out = BytesIO()
    result.save(out, "JPEG", quality=90)
    return out.getvalue()


if __name__ == "__main__":
    sys.stdout.buffer.write(show(sys.argv[1], sys.stdin.buffer.read()))
