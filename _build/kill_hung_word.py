"""用 Win32 内核快照毫秒级清理无可见窗口的卡死后台 WINWORD.EXE 进程（不触碰 WMI，不伤及用户打开的前台窗口）。"""
import ctypes
from ctypes import wintypes

TH32CS_SNAPPROCESS = 0x00000002
PROCESS_TERMINATE = 0x0001


class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", wintypes.LONG),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260),
    ]


user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

visible_pids = set()


@ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
def enum_cb(hwnd, _):
    if user32.IsWindowVisible(hwnd):
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        visible_pids.add(pid.value)
    return True


user32.EnumWindows(enum_cb, 0)

snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
pe = PROCESSENTRY32W()
pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
killed = []
if kernel32.Process32FirstW(snap, ctypes.byref(pe)):
    while True:
        name = pe.szExeFile.lower()
        pid = pe.th32ProcessID
        if name == "winword.exe" and pid not in visible_pids:
            h = kernel32.OpenProcess(PROCESS_TERMINATE, False, pid)
            if h:
                kernel32.TerminateProcess(h, 1)
                kernel32.CloseHandle(h)
                killed.append(pid)
        if not kernel32.Process32NextW(snap, ctypes.byref(pe)):
            break
kernel32.CloseHandle(snap)
print("killed headless WINWORD pids:", killed)
