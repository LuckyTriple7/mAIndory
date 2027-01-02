"""What takes up the main memory and the processor: every program, and what belongs to none of them. And how an AMD card is doing."""
import collections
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
        """The values of each counter with the names of what they belong to."""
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
        return [(items[i].name, items[i].counter.value) for i in range(count.value) if not items[i].counter.status]


@functools.cache  # opening takes almost half a second, so only when it is needed
def outside():
    """Memory no program owns: what graphics cards borrow, all together and for each program, then the kernel with its drivers."""
    return Counters(r"\GPU Adapter Memory(*)\Shared Usage", r"\GPU Process Memory(*)\Shared Usage", r"\Memory\Pool Nonpaged Bytes", r"\Memory\Pool Paged Resident Bytes",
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


def with_process(pid, do=lambda handle: True):
    """Only for what Windows lets this program make smaller; not its own services and other users' programs."""
    kernel = ctypes.WinDLL("kernel32")
    kernel.OpenProcess.restype = wintypes.HANDLE
    handle = wintypes.HANDLE(kernel.OpenProcess(0x1100, False, pid))  # PROCESS_SET_QUOTA, PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return False
    try:
        return bool(do(handle))
    finally:
        kernel.CloseHandle(handle)


def empty(pids):
    """Moves the memory of these processes out of the RAM, they fetch back what they need. Returns the bytes this made free."""
    size = lambda: sum(x[2] for x in processes() if x[0] in pids)
    before = size()
    for pid in pids:
        with_process(pid, ctypes.windll.kernel32.K32EmptyWorkingSet)
    return max(0, before - size())


def empty_program(name):
    return empty({x[0] for x in processes() if x[1] == name and x[0] != os.getpid()})


def front():
    """Number of the process whose window someone is working in, 0 without one."""
    pid, user = wintypes.DWORD(), ctypes.WinDLL("user32")
    user.GetForegroundWindow.restype = wintypes.HWND
    user.GetWindowThreadProcessId(wintypes.HWND(user.GetForegroundWindow()), ctypes.byref(pid))
    return pid.value


def large(found, front, least=200 * 2**20):
    """The processes of all programs from this size on, without mAIndory and the program in front."""
    sizes, kept = collections.Counter(), {name for pid, name, *_ in found if pid == front}
    for _, name, memory, _ in found:
        sizes[name] += memory
    return {pid for pid, name, *_ in found if sizes[name] >= least and name not in kept and pid != os.getpid()}


boosted = float("-inf")


def boost(high=90, pause=300):
    """Moves the large programs out if the RAM is almost full. Returns the bytes, None if it was not needed or has just been done: they fetch back what they use."""
    global boosted
    if os.name != "nt" or psutil.virtual_memory().percent <= high or time.monotonic() - boosted < pause:
        return None
    boosted = time.monotonic()
    return empty(large(processes(), front()))


def usage(wait=1):
    """The programs as name, number of processes, bytes, percent of the whole processor, measured over a moment, and whether their memory can be moved out."""
    before, start = {x[0]: x[3] for x in processes()}, time.perf_counter()
    time.sleep(wait)
    now, span = processes(), (time.perf_counter() - start) * psutil.cpu_count()
    programs = {}
    for pid, name, memory, seconds in now:
        own = pid == os.getpid()
        row = programs.setdefault("mAIndory" if own else name, [0, 0, 0, False])
        row[0] += 1
        row[1] += memory
        row[2] += max(0, seconds - before.get(pid, 0)) / span * 100  # below 0: the number went to a new process
        row[3] = row[3] or os.name == "nt" and not own and with_process(pid)
    ram = psutil.virtual_memory()
    used = ram.total - ram.available
    left, others = max(0, used - sum(x[1] for x in programs.values())), {}
    cards, lent, *kernel = outside().read()
    # What mAIndory lends to the card is memory of its own and counted there
    graphics = sum(x for _, x in cards) - sum(x for name, x in lent if name.startswith(f"pid_{os.getpid()}_"))
    for name, amount in (("kernel", sum(x for part in kernel for _, x in part)), ("graphics", max(0, graphics)), ("rest", left)):
        others[name] = min(int(amount), left)  # a program may own a part of it already
        left -= others[name]
    return {"used": used, "total": ram.total, "programs": [[name, *row] for name, row in programs.items()], "others": {k: v for k, v in others.items() if v}}


class Adapter(ctypes.Structure):
    """D3DKMT_ADAPTERINFO of the Windows API, like the following."""
    _fields_ = [("handle", wintypes.UINT), ("low", wintypes.DWORD), ("high", wintypes.DWORD), ("sources", wintypes.ULONG), ("move", wintypes.BOOL)]


class Adapters(ctypes.Structure):
    _fields_ = [("count", wintypes.ULONG), ("items", ctypes.POINTER(Adapter))]


class Question(ctypes.Structure):
    _fields_ = [("handle", wintypes.UINT), ("kind", wintypes.UINT), ("data", ctypes.c_void_p), ("size", wintypes.UINT)]


class Segments(ctypes.Structure):
    KIND = 3
    _fields_ = [(x, ctypes.c_uint64) for x in ("own", "system", "shared")]


class Names(ctypes.Structure):
    KIND = 8
    _fields_ = [(x, ctypes.c_wchar * 260) for x in ("name", "bios", "dac", "chip")]


class Ids(ctypes.Structure):
    KIND = 31
    _fields_ = [(x, ctypes.c_uint32) for x in ("index", "vendor", "device", "sub_vendor", "sub_system", "revision", "bus")]


class Performance(ctypes.Structure):
    KIND = 62
    _fields_ = [("index", ctypes.c_uint32), *((x, ctypes.c_uint64) for x in ("clock", "max_clock", "max_clock_oc", "bandwidth", "pcie")),
                *((x, ctypes.c_uint32) for x in ("fan", "power", "heat")), ("state", ctypes.c_ubyte)]


@functools.cache
def engines():
    counters = Counters(r"\GPU Engine(*)\Utilization Percentage", r"\GPU Adapter Memory(*)\Dedicated Usage")
    counters.read()  # the usage is measured since the reading before
    return counters


def ask(handle, kind):
    answer = kind()
    question = Question(handle, kind.KIND, ctypes.addressof(answer), ctypes.sizeof(answer))
    return None if ctypes.windll.gdi32.D3DKMTQueryAdapterInfo(ctypes.byref(question)) else answer


def card(vendor=0x1002):
    """How the graphics card is doing, as the Task Manager of Windows reads it: AMD brings no nvidia-smi. The one with the most memory of its own,
    as a Radeon inside the processor is listed too. None without such a card. Bytes, percent and Celsius."""
    if os.name != "nt":
        return None
    gdi, best = ctypes.windll.gdi32, None
    listed = Adapters(0, None)
    if gdi.D3DKMTEnumAdapters2(ctypes.byref(listed)) or not listed.count:  # first only how many
        return None
    items = (Adapter * listed.count)()
    listed.items = items
    if gdi.D3DKMTEnumAdapters2(ctypes.byref(listed)):
        return None
    for adapter in items[:listed.count]:
        ids, memory = ask(adapter.handle, Ids), ask(adapter.handle, Segments)
        if ids and memory and ids.vendor == vendor and (not best or memory.own > best["total"]):
            name, now = ask(adapter.handle, Names), ask(adapter.handle, Performance)
            best = {"name": name.name if name else "", "total": memory.own, "heat": now.heat / 10 if now and now.heat else None, "id": f"luid_0x{adapter.high:08X}_0x{adapter.low:08X}_"}
        gdi.D3DKMTCloseAdapter(ctypes.byref(wintypes.UINT(adapter.handle)))
    if best:
        here, load = best.pop("id").lower(), collections.Counter()
        usage, memory = engines().read()
        for name, value in usage:  # one for each program and engine; the busiest engine counts
            if here in name.lower():
                load[name.lower().split("_eng_")[1]] += value
        best.update(load=min(100, max(load.values(), default=0)), used=int(sum(value for name, value in memory if here in name.lower())))
    return best
