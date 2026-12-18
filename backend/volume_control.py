
import ctypes
import os


# Windows volume key codes
VOLUME_UP = 0xAF
VOLUME_DOWN = 0xAE

KEY_RELEASE = 0x0002


def press_volume_key(key_code):

    if os.name != "nt":
        raise OSError("Volume control is supported on Windows only.")

    user32 = ctypes.WinDLL("user32", use_last_error=True)

    user32.keybd_event.argtypes = [
        ctypes.c_ubyte,
        ctypes.c_ubyte,
        ctypes.c_ulong,
        ctypes.c_void_p
    ]

    user32.keybd_event.restype = None

    user32.keybd_event(key_code, 0, 0, None)
    user32.keybd_event(key_code, 0, KEY_RELEASE, None)


def increase_volume():

    press_volume_key(VOLUME_UP)

    return "Volume increased"


def decrease_volume():

    press_volume_key(VOLUME_DOWN)

    return "Volume decreased"


if __name__ == "__main__":

    print("Testing volume control...")

    increase_volume()

    print("Volume increased successfully.")
