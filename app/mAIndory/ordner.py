"""The window of Windows for choosing a folder. A browser never tells a page the path of a folder, so the program itself opens it on this computer."""
import ctypes
import os
import uuid
from ctypes import wintypes

CANCELLED = 0x800704C7


class Call(ctypes.Structure):
    """A COM object: a pointer to the table of its functions."""
    _fields_ = [("table", ctypes.POINTER(ctypes.c_void_p))]


def call(thing, number, *values):
    """Calls the function with this number in the table; strings and numbers go in as they are."""
    kinds = [ctypes.c_wchar_p if isinstance(x, str) else ctypes.c_uint32 if isinstance(x, int) else ctypes.c_void_p for x in values]
    function = ctypes.WINFUNCTYPE(ctypes.c_uint32, ctypes.c_void_p, *kinds)(thing.contents.table[number])
    return function(ctypes.cast(thing, ctypes.c_void_p), *values)


def guid(text):
    return ctypes.create_string_buffer(uuid.UUID(text).bytes_le, 16)


def choose(title, start):
    """Shows the window and returns the chosen folder, or "" if it was closed without a choice. Needs a thread of its own."""
    ole, user, shell = ctypes.WinDLL("ole32"), ctypes.WinDLL("user32"), ctypes.WinDLL("shell32")
    user.CreateWindowExW.restype = wintypes.HWND
    user.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD, *[ctypes.c_int] * 4, wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, ctypes.c_void_p]
    user.DestroyWindow.argtypes = user.SetForegroundWindow.argtypes = [wintypes.HWND]
    ole.CoTaskMemFree.argtypes = [ctypes.c_void_p]
    ole.CoInitializeEx(None, 2)
    window, item, found, text, owner = ctypes.POINTER(Call)(), ctypes.POINTER(Call)(), ctypes.POINTER(Call)(), ctypes.c_void_p(), None
    try:
        if ole.CoCreateInstance(guid("DC1C5A9C-E88A-4dde-A5A1-60F82A20AEF7"), None, 1, guid("D57C7288-D4AD-4768-BE02-9D969532D960"), ctypes.byref(window)):
            raise OSError("no window for folders")
        call(window, 9, 0x20 | 0x40 | 0x8)  # SetOptions: folders, only real ones, keep the working folder
        call(window, 17, title)  # SetTitle
        while start and not os.path.isdir(start):  # the nearest one that exists
            start = os.path.dirname(start) if os.path.dirname(start) != start else ""
        if start and not shell.SHCreateItemFromParsingName(ctypes.c_wchar_p(os.path.normpath(start)), None, guid("43826D1E-E718-42EE-BC55-A1E261C37BFE"), ctypes.byref(item)):
            call(window, 12, item)  # SetFolder
        # The program has no window of its own, so this one would open behind the browser. An invisible owner that stays on top keeps it in front
        owner = user.CreateWindowExW(0x8 | 0x80, "STATIC", title, 0x80000000, user.GetSystemMetrics(0) // 3, user.GetSystemMetrics(1) // 4, 0, 0, None, None, None, None)
        user.SetForegroundWindow(owner)
        answer = call(window, 3, ctypes.c_void_p(owner))  # Show, waits for the choice
        if answer == CANCELLED:
            return ""
        if answer or call(window, 20, ctypes.byref(found)) or call(found, 5, 0x80058000, ctypes.byref(text)):  # GetResult, GetDisplayName as a path
            raise OSError("no folder")
        return ctypes.wstring_at(text)
    finally:
        ole.CoTaskMemFree(text)
        for thing in (found, item, window):
            if thing:
                call(thing, 2)  # Release
        if owner:
            user.DestroyWindow(owner)
        ole.CoUninitialize()
