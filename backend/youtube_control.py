
import ctypes
import os

KEYEVENTF_KEYUP = 0x0002

VK_SPACE = 0x20
VK_M = 0x4D
VK_LEFT = 0x25
VK_RIGHT = 0x27
VK_SHIFT = 0x10
VK_N = 0x4E
VK_P = 0x50

WM_CLOSE = 0x0010


def get_active_window():
    if os.name != "nt":
        raise OSError("Windows only")

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    hwnd = user32.GetForegroundWindow()

    buffer = ctypes.create_unicode_buffer(512)
    user32.GetWindowTextW(hwnd, buffer, 512)

    return hwnd, buffer.value


def press_key(key):
    if os.name != "nt":
        raise OSError("Windows only")

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.keybd_event(key, 0, 0, None)
    user32.keybd_event(key, 0, KEYEVENTF_KEYUP, None)


def press_shift_key(key):
    press_key(VK_SHIFT)
    press_key(key)
    press_key(VK_SHIFT)


def play_pause():
    press_key(VK_SPACE)
    return "YouTube play/pause command sent"


def mute_unmute():
    press_key(VK_M)
    return "YouTube mute/unmute command sent"


def rewind_video():
    press_key(VK_LEFT)
    return "YouTube rewind command sent"


def forward_video():
    press_key(VK_RIGHT)
    return "YouTube forward command sent"


def next_video():
    press_shift_key(VK_N)
    return "YouTube next video command sent"


def previous_video():
    press_shift_key(VK_P)
    return "YouTube previous video command sent"


def close_youtube_window():
    hwnd, title = get_active_window()

    if "youtube" not in title.lower():
        return "Close cancelled: active window is not identified as YouTube"

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    result = user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)

    if not result:
        raise ctypes.WinError(ctypes.get_last_error())

    return "YouTube browser window close requested"


if __name__ == "__main__":
    print("YouTube control module loaded successfully.")
