
"""
Map hand gestures to Spotify actions.
"""

GESTURE_ACTIONS = {
    "OPEN_PALM": "spotify_play_pause",
    "INDEX_UP": "spotify_next_track",
    "TWO_FINGERS": "spotify_previous_track",
}


def get_action(gesture):
    if not isinstance(gesture, str):
        return "unknown_action"

    return GESTURE_ACTIONS.get(gesture, "unknown_action")


def process_gesture(gesture):
    action = get_action(gesture)

    return {
        "gesture": gesture,
        "action": action,
        "status": (
            "recognized"
            if action != "unknown_action"
            else "ignored"
        )
    }


if __name__ == "__main__":
    for gesture in GESTURE_ACTIONS:
        print(gesture, "->", get_action(gesture))
