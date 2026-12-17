ALLOWED_ACTIONS = frozenset(
    {"next_slide", "previous_slide", "pause_demo"}
)


def request_action(action: str, confirmed: bool = False) -> dict[str, str]:
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        raise ValueError("Action is not allowlisted.")
    if not isinstance(confirmed, bool):
        raise ValueError("confirmed must be a boolean.")

    if not confirmed:
        return {
            "action": action,
            "status": "confirmation_required",
            "message": f"Confirm {action} to proceed.",
        }

    return {
        "action": action,
        "status": "approved_not_executed",
        "message": "Action approved; no presentation-control target is connected.",
    }