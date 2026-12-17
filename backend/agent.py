from backend.action_tool import request_action


GESTURE_ACTIONS = {
    "swipe_right": "next_slide",
    "swipe_left": "previous_slide",
    "open_palm": "pause_demo",
}


def handle_gesture(
    gesture_label: str,
    confirmed: bool = False,
) -> dict[str, str]:
    if not isinstance(gesture_label, str) or gesture_label not in GESTURE_ACTIONS:
        raise ValueError("Gesture label is not supported.")

    action = GESTURE_ACTIONS[gesture_label]
    result = request_action(action, confirmed)
    return {"gesture": gesture_label, **result}