SAFE_ERROR_MESSAGES = {
    "invalid_request": "The request is invalid. Check the submitted fields.",
    "ai_not_configured": (
        "Your message was saved, but no AI response was generated because "
        "no model provider is configured."
    ),
    "database_unavailable": "Local storage is unavailable. Please try again later.",
    "camera_unavailable": (
        "Camera access is not available because camera support is not connected."
    ),
}


def get_health_status() -> dict[str, str]:
    return {"status": "healthy"}


def get_safe_error_message(error_code: str) -> str:
    if not isinstance(error_code, str) or error_code not in SAFE_ERROR_MESSAGES:
        raise ValueError("Unknown safe error code.")
    return SAFE_ERROR_MESSAGES[error_code]