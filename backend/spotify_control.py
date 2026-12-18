
import ctypes
import os

# Windows media key codes
PLAY_PAUSE = 0xB3
NEXT_TRACK = 0xB0
PREVIOUS_TRACK = 0xB1

KEY_RELEASE = 0x0002


def press_media_key(key_code):

    if os.name != "nt":
        raise OSError("This module supports Windows only.")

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


def play_pause():
    press_media_key(PLAY_PAUSE)
    return "Spotify play/pause command sent"


def next_track():
    press_media_key(NEXT_TRACK)
    return "Spotify next-track command sent"


def previous_track():
    press_media_key(PREVIOUS_TRACK)
    return "Spotify previous-track command sent"


if __name__ == "__main__":

    print("Testing Spotify media controls")

    play_pause()

    print("Play/Pause command sent successfully.")
