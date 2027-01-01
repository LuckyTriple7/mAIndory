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
    def record(error, text="Exception in callback _ProactorBasePipeTransport._call_connection_lost()"):
        return logging.LogRecord("asyncio", logging.ERROR, "", 0, text, (), error and (type(error), error, None))
    assert [absturz.matters(x) for x in (record(ConnectionResetError()), record(ConnectionResetError(), "Exception in callback other()"), record(OSError()), record(None))] == [False, True, True, True]
    folder = tempfile.mkdtemp(prefix="mAIndory-test-")
    checks = []
    errors, log = absturz.Errors(lambda: "prompt", lambda: checks.append(len(errors.last))), logging.getLogger("mAIndory-test")
    log.propagate = False
    log.addHandler(errors)
    try:
        path = os.path.join(folder, "absturz.txt")
        log.error("Failed to validate prompt: Ein Geheimnis")
        log.error("Traceback (most recent call last):\nRuntimeError: CUDA error: unknown error")
        log.error("Traceback (most recent call last):\nValueError: etwas anderes")
        assert checks == [1], "only a driver error asks the card, after it was noted"
        log.error("Traceback (most recent call last):\nRuntimeError: HIP error: unknown error")
        assert checks == [1, 3], "the same with an AMD card"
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
