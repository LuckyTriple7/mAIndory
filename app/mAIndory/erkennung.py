"""Estimates whether a picture was made with AI. Runs on the processor, so it neither waits for the graphics card nor takes its memory."""
import os
from io import BytesIO

import torch
from PIL import Image, ImageOps

FILES = "config.json", "preprocessor_config.json", "model.safetensors"  # haywoodsloan/ai-image-detector-deploy


def find(folders):
    """The first folder with the whole model, or None."""
    return next((x for x in folders if all(os.path.isfile(os.path.join(x, name)) for name in FILES)), None)


def estimate(folder, data):
    """How sure the model is that the picture was made with AI, from 0 to 1. The model is loaded each time, that takes about a second and keeps 0.8 GB of memory free."""
    from transformers import AutoImageProcessor, AutoModelForImageClassification
    with Image.open(BytesIO(data)) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
    memory = BytesIO()
    image.save(memory, "JPEG", quality=95)  # as it was tested; otherwise a PNG and a JPG of the same picture are judged differently
    prepare = AutoImageProcessor.from_pretrained(folder, local_files_only=True)
    model = AutoModelForImageClassification.from_pretrained(folder, local_files_only=True).eval()
    with torch.inference_mode():
        scores = model(**prepare(images=Image.open(memory), return_tensors="pt")).logits.softmax(-1)[0]
    return scores[model.config.label2id["artificial"]].item()
