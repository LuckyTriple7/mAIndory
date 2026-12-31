"""What takes up the main memory and the processor: every program, and what belongs to none of them."""
import ctypes
import functools
import os
import struct
import time
from ctypes import wintypes

import psutil


class CounterValue(ctypes.Structure):
    """PDH_FMT_COUNTERVALUE of the Windows API, read as a double."""
    _fields_ = [("status", wintypes.DWORD), ("value", ctypes.c_double)]


class CounterItem(ctypes.Structure):
    """PDH_FMT_COUNTERVALUE_ITEM_W of the Windows API."""
    _fields_ = [("name", wintypes.LPWSTR), ("counter", CounterValue)]


class Counters:
    """Performance counters of Windows; elsewhere they have no values."""
    def __init__(self, *paths):
        self.query, self.handles = wintypes.HANDLE(), [wintypes.HANDLE() for _ in paths]
        try:
            ctypes.windll.pdh.PdhOpenQueryW(None, None, ctypes.byref(self.query))
            for path, handle in zip(paths, self.handles):
                ctypes.windll.pdh.PdhAddEnglishCounterW(self.query, path, None, ctypes.byref(handle))
        except (AttributeError, OSError):
            pass

    def read(self):
        """The values of each counter, one for each device."""
        if any(self.handles):
            ctypes.windll.pdh.PdhCollectQueryData(self.query)
        return [self.values(x) for x in self.handles]

    @staticmethod
    def values(handle):
        if not handle:
            return []
        pdh, size, count = ctypes.windll.pdh, wintypes.DWORD(0), wintypes.DWORD(0)
        pdh.PdhGetFormattedCounterArrayW(handle, 0x200, ctypes.byref(size), ctypes.byref(count), None)
        data = ctypes.create_string_buffer(size.value)
        if not size.value or pdh.PdhGetFormattedCounterArrayW(handle, 0x200, ctypes.byref(size), ctypes.byref(count), data):
            return []
        items = ctypes.cast(data, ctypes.POINTER(CounterItem))
        return [items[i].counter.value for i in range(count.value) if not items[i].counter.status]


@functools.cache  # opening takes almost half a second, so only when it is needed
def outside():
    """Memory no program owns: what graphics cards borrow, then the kernel with its drivers."""
    return Counters(r"\GPU Adapter Memory(*)\Shared Usage", r"\Memory\Pool Nonpaged Bytes", r"\Memory\Pool Paged Resident Bytes",
                    r"\Memory\System Cache Resident Bytes", r"\Memory\System Driver Resident Bytes")


def processes():
    """Number, name, memory of its own and seconds of processor time of every process, also those of Windows."""
    if os.name != "nt":
        return [(x.pid, x.info["name"], x.info["memory_info"].rss, sum(x.info["cpu_times"][:2]))
                for x in psutil.process_iter(["name", "memory_info", "cpu_times"]) if x.info["memory_info"] and x.info["cpu_times"]]
    # psutil asks for each process on its own, which takes more than a second; Windows also gives all at once (SYSTEM_PROCESS_INFORMATION, 64-bit)
    size = wintypes.ULONG(2**20)
    while True:
        data = ctypes.create_string_buffer(size.value)
        status = ctypes.windll.ntdll.NtQuerySystemInformation(5, data, len(data), ctypes.byref(size)) & 0xFFFFFFFF
        if status != 0xC0000004:  # too small, size now says how much it takes
            break
        size.value += 2**16  # new ones may start meanwhile
    if status:
        raise OSError(f"NtQuerySystemInformation: {status:#x}")
    found, at, raw, start = [], 0, data.raw, ctypes.addressof(data)
    while True:
        following, own = struct.unpack_from("<I4xq", raw, at)
        user, kernel, length, name, pid = struct.unpack_from("<qqH6xQ8xQ", raw, at + 40)
        if pid:  # 0 is the idle processor
            found.append((pid, raw[name - start:name - start + length].decode("utf-16-le", "replace"), own, (user + kernel) / 1e7))
        if not following:
            return found
        at += following


def usage(wait=1):
    """The programs as name, number of processes, bytes and percent of the whole processor, measured over a moment."""
    before, start = {x[0]: x[3] for x in processes()}, time.perf_counter()
    time.sleep(wait)
    now, span = processes(), (time.perf_counter() - start) * psutil.cpu_count()
    programs = {}
    for pid, name, memory, seconds in now:
        row = programs.setdefault("mAIndory" if pid == os.getpid() else name, [0, 0, 0])
        row[0] += 1
        row[1] += memory
        row[2] += max(0, seconds - before.get(pid, 0)) / span * 100  # below 0: the number went to a new process
    ram = psutil.virtual_memory()
    used = ram.total - ram.available
    left, others = max(0, used - sum(x[1] for x in programs.values())), {}
    graphics, *kernel = outside().read()
    for name, amount in (("graphics", sum(graphics)), ("kernel", sum(map(sum, kernel))), ("rest", left)):
        others[name] = min(int(amount), left)  # a program may own a part of it already
        left -= others[name]
    return {"used": used, "total": ram.total, "programs": [[name, *row] for name, row in programs.items()], "others": {k: v for k, v in others.items() if v}}
