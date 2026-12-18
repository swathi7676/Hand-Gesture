
import ctypes
import os

KEYEVENTF_KEYUP = 0x0002

VK_RIGHT = 0x27
VK_LEFT = 0x25
VK_ESCAPE = 0x1B


def press_key(key):
    if os.name != "nt":
        raise OSError("Windows only")

    user32 = ctypes.WinDLL("user32", use_last_error=True)

    user32.keybd_event(key, 0, 0, None)
    user32.keybd_event(key, 0, KEYEVENTF_KEYUP, None)


def next_slide():
    press_key(VK_RIGHT)
    return "Next slide command sent"


def previous_slide():
    press_key(VK_LEFT)
    return "Previous slide command sent"


def exit_presentation():
    press_key(VK_ESCAPE)
    return "Exit presentation command sent"


if __name__ == "__main__":
    print("Presentation control module loaded successfully.")
