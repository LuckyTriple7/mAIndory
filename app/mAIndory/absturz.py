"""Writes absturz.txt after a crash: what went wrong, at which step and how full the memory was. Never a prompt."""
import collections
import logging
import os
import time
import traceback

import psutil


class Errors(logging.Handler):
    """Keeps the last errors ComfyUI reports with their way through the program: the first one tells the cause, the worker often dies of a later one. Other messages could quote a prompt."""
    def __init__(self, step, check=lambda: None):
        super().__init__(logging.ERROR)
        self.check = check  # looks after an error of the driver whether the card still answers
        self.step = step  # asked at once: ComfyUI forgets it before the worker dies
        self.last = collections.deque(maxlen=3)

    def emit(self, record):
        try:
            text = record.getMessage()
            if text.startswith("Traceback"):
                self.last.append(f"{time.strftime('%H:%M:%S')}, Schritt {self.step() or 'unbekannt'}:\n{text}")
                if "CUDA error" in text or "HIP error" in text:  # HIP: AMD
                    self.check()
        except Exception:
            self.handleError(record)  # like every handler: a wrong message must not stop the program


def matters(record):
    """Python 3.13 on Windows reports an error when the browser has already closed a connection that is just being closed; 3.14 says nothing."""
    return not (record.exc_info and isinstance(record.exc_info[1], ConnectionResetError) and "_call_connection_lost" in record.getMessage())


def write(path, error, step, earlier, cards):
    """Adds one crash to the file; a file that has grown large starts anew."""
    ram, swap, own = psutil.virtual_memory(), psutil.swap_memory(), psutil.Process().memory_info()
    gb = lambda size: f"{size / 2**30:.1f} GB"
    lines = [f"===== Absturz am {time.strftime('%d.%m.%Y um %H:%M:%S')} =====",
             f"Schritt: {step or 'unbekannt'}",
             f"RAM frei: {gb(ram.available)} von {gb(ram.total)}",
             f"Auslagerungsdatei frei: {gb(swap.free)} von {gb(swap.total)}",
             f"mAIndory belegt: {gb(own.rss)} im RAM, {gb(own.vms)} insgesamt",
             *(f"Grafikkarte: {', '.join(card)}" for card in cards),
             "", "Womit das Programm endete:", "".join(traceback.format_exception(type(error), error, error.__traceback__)),
             *(f"Vorher gemeldet um {text}" for text in earlier)]
    # A message could be long, its beginning says enough
    text = "\n".join(line[:300] for line in "\n".join(lines).splitlines()) + "\n\n"
    small = os.path.exists(path) and os.path.getsize(path) < 200_000
    with open(path, "a" if small else "w", encoding="utf-8") as file:
        file.write(text)
