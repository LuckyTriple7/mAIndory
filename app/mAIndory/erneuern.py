"""Installs the newest version of mAIndory over this one. Windows only."""
import os
import subprocess
import tempfile
import urllib.request
import zipfile
from io import BytesIO


def load(url, home):
    """The new version brings its own installer, which replaces the program; pictures, models, settings and ComfyUI stay."""
    with urllib.request.urlopen(url, timeout=60) as answer:
        archive = zipfile.ZipFile(BytesIO(answer.read()))
    with tempfile.TemporaryDirectory(prefix="mAIndory-update-", ignore_cleanup_errors=True) as folder:
        archive.extractall(folder)
        script = os.path.join(folder, archive.namelist()[0].split("/")[0], "Install-mAIndory.ps1")
        done = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script, "-Target", home, "-Update"],
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900, creationflags=subprocess.CREATE_NO_WINDOW)
    said = done.stdout.decode("oem", "replace")
    print(said)
    if done.returncode:
        raise OSError(said.strip().rpartition("\n")[2])
