
from backend.spotify_control import (
    play_pause as spotify_play_pause,
    next_track as spotify_next_track,
    previous_track as spotify_previous_track,
)

from backend.volume_control import (
    increase_volume,
    decrease_volume,
)

from backend.brightness_control import (
    increase_brightness,
    decrease_brightness,
)

from backend.presentation_control import (
    next_slide,
    previous_slide,
)


ALLOWED_ACTIONS = {
    "spotify_play_pause",
    "spotify_next_track",
    "spotify_previous_track",
    "volume_increase",
    "volume_decrease",
    "brightness_increase",
    "brightness_decrease",
    "next_slide",
    "previous_slide",
}


def execute_action(action):

    actions = {
        "spotify_play_pause": spotify_play_pause,
        "spotify_next_track": spotify_next_track,
        "spotify_previous_track": spotify_previous_track,
        "volume_increase": increase_volume,
        "volume_decrease": decrease_volume,
        "brightness_increase": increase_brightness,
        "brightness_decrease": decrease_brightness,
        "next_slide": next_slide,
        "previous_slide": previous_slide,
    }

    if action not in ALLOWED_ACTIONS:
        raise ValueError("Action is not allowed.")

    result = actions[action]()

    return result


def request_action(action, confirmed=False):

    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        return {
            "action": str(action),
            "status": "invalid_action",
            "message": "Action is not allowed."
        }

    if not confirmed:
        return {
            "action": action,
            "status": "confirmation_required",
            "message": f"Confirm {action} to proceed."
        }

    try:

        result = execute_action(action)

        return {
            "action": action,
            "status": "executed",
            "message": str(result)
        }

    except Exception as error:

        return {
            "action": action,
            "status": "execution_failed",
            "message": str(error)
        }
