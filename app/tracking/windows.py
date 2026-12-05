"""Windows API katmanı (ctypes). Diğer platformlarda boş değer döner."""
import sys
from dataclasses import dataclass

import psutil


@dataclass
class Snapshot:
    process: str | None  # ör. "code.exe"
    title: str
    idle_seconds: float
    locked: bool


if sys.platform == "win32":
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.UINT), ("dwTime", wintypes.DWORD)]

    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    # 64-bit'te tutamaçların kırpılmaması için tipler açıkça tanımlanır
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.EnumChildWindows.argtypes = [wintypes.HWND, WNDENUMPROC, wintypes.LPARAM]
    user32.GetLastInputInfo.argtypes = [ctypes.POINTER(LASTINPUTINFO)]
    user32.OpenInputDesktop.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    user32.OpenInputDesktop.restype = wintypes.HANDLE
    user32.SwitchDesktop.argtypes = [wintypes.HANDLE]
    user32.CloseDesktop.argtypes = [wintypes.HANDLE]
    kernel32.GetTickCount.restype = wintypes.DWORD

    def _pid(hwnd) -> int:
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        return pid.value

    def _name(pid: int) -> str | None:
        try:
            return psutil.Process(pid).name().lower()
        except (psutil.Error, ValueError):
            return None

    def _uwp_child(hwnd, host_pid: int) -> str | None:
        """Mağaza uygulamaları ApplicationFrameHost içinde görünür; asıl süreci bul."""
        found: list[str] = []

        def visit(child, _):
            pid = _pid(child)
            if pid != host_pid:
                name = _name(pid)
                if name:
                    found.append(name)
                    return False
            return True

        user32.EnumChildWindows(hwnd, WNDENUMPROC(visit), 0)
        return found[0] if found else None

    def idle_seconds() -> float:
        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(info)
        if not user32.GetLastInputInfo(ctypes.byref(info)):
            return 0.0
        # 49 günde bir taşan 32-bit sayaç için maske
        return ((kernel32.GetTickCount() - info.dwTime) & 0xFFFFFFFF) / 1000

    def is_locked() -> bool:
        desktop = user32.OpenInputDesktop(0, False, 0x0100)  # DESKTOP_SWITCHDESKTOP
        if not desktop:
            return True
        try:
            return not user32.SwitchDesktop(desktop)
        finally:
            user32.CloseDesktop(desktop)

    def snapshot() -> Snapshot:
        locked = is_locked()
        hwnd = user32.GetForegroundWindow()
        process, title = None, ""
        if hwnd and not locked:
            pid = _pid(hwnd)
            process = _name(pid)
            if process == "applicationframehost.exe":
                process = _uwp_child(hwnd, pid) or process
            if process == "lockapp.exe":
                process, locked = None, True
            length = user32.GetWindowTextLengthW(hwnd)
            buffer = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buffer, length + 1)
            title = buffer.value
        return Snapshot(process, title, idle_seconds(), locked)

else:
    def snapshot() -> Snapshot:
        return Snapshot(None, "", 0.0, False)
