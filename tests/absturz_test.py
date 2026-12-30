"""The report after a crash alone. Called by test.py."""
import logging
import os
import shutil
import sys
import tempfile

from nachbau import APP

sys.path.insert(0, str(APP))
import absturz


def check():
    folder = tempfile.mkdtemp(prefix="mAIndory-test-")
    errors, log = absturz.Errors(lambda: "prompt"), logging.getLogger("mAIndory-test")
    log.propagate = False
    log.addHandler(errors)
    try:
        path = os.path.join(folder, "absturz.txt")
        log.error("Failed to validate prompt: Ein Geheimnis")
        log.error("Traceback (most recent call last):\nRuntimeError: CUDA error: unknown error")
        try:
            raise RuntimeError("das Ende" + "x" * 1000)
        except RuntimeError as err:
            for _ in range(2):
                absturz.write(path, err, "sample", errors.last, [["Testkarte", "621.47"]])
        with open(path, encoding="utf-8") as file:
            text = file.read()
        assert text.count("===== Absturz am") == 2, "the earlier one stays"
        assert "Schritt: sample" in text and "Schritt prompt:" in text and "Testkarte, 621.47" in text and "CUDA error: unknown error" in text and "das Ende" in text
        assert "Geheimnis" not in text and max(map(len, text.splitlines())) <= 300
        with open(path, "w", encoding="utf-8") as file:
            file.write("x" * 200_000)
        absturz.write(path, RuntimeError("ohne Verlauf"), None, [], [])
        with open(path, encoding="utf-8") as file:
            text = file.read()
        assert text.startswith("===== Absturz am") and "Schritt: unbekannt" in text, "a large file starts anew"
    finally:
        log.removeHandler(errors)
        shutil.rmtree(folder)


if __name__ == "__main__":
    check()
    print("ok")
