#!/bin/sh
# Makes a Krea 2 LoRA from fal.ai usable: sh "LoRA umwandeln.sh" [file]
home=$(dirname "$0")
exec "$home/venv/bin/python" -I "$home/ComfyUI/custom_nodes/mAIndory/convert.py" "$home" "$1"
