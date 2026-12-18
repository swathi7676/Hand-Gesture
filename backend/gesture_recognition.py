
import math


# ==========================================
# CONVERT MEDIAPIPE LANDMARKS
# ==========================================

def convert_landmarks(landmarks):

    converted = []

    for point in landmarks:

        # MediaPipe landmark object
        if hasattr(point, "x") and hasattr(point, "y"):

            converted.append({
                "x": float(point.x),
                "y": float(point.y),
                "z": float(getattr(point, "z", 0.0))
            })

        # Dictionary landmark
        elif isinstance(point, dict):

            converted.append({
                "x": float(point["x"]),
                "y": float(point["y"]),
                "z": float(point.get("z", 0.0))
            })

        else:
            return None

    return converted


# ==========================================
# DISTANCE CALCULATION
# ==========================================

def calculate_distance(point1, point2):

    return math.sqrt(
        (point1["x"] - point2["x"]) ** 2
        + (point1["y"] - point2["y"]) ** 2
        + (point1["z"] - point2["z"]) ** 2
    )


# ==========================================
# FINGER DETECTION
# ==========================================

def is_finger_extended(landmarks, tip_id, pip_id):

    tip = landmarks[tip_id]
    pip = landmarks[pip_id]

    # Finger tip should be above its PIP joint
    return tip["y"] < pip["y"] - 0.02


# ==========================================
# THUMB DETECTION
# ==========================================

def is_thumb_extended(landmarks):

    thumb_tip = landmarks[4]
    thumb_ip = landmarks[3]
    index_mcp = landmarks[5]

    thumb_distance = calculate_distance(
        thumb_tip,
        index_mcp
    )

    palm_width = calculate_distance(
        landmarks[5],
        landmarks[17]
    )

    return (
        thumb_distance > palm_width * 0.55
        and abs(thumb_tip["x"] - thumb_ip["x"]) > 0.025
    )


# ==========================================
# GESTURE RECOGNITION
# ==========================================

def recognize_gesture(landmarks):

    if landmarks is None:
        return "UNKNOWN"

    if len(landmarks) != 21:
        return "UNKNOWN"

    landmarks = convert_landmarks(landmarks)

    if landmarks is None:
        return "UNKNOWN"

    # Detect four fingers
    index_up = is_finger_extended(landmarks, 8, 6)
    middle_up = is_finger_extended(landmarks, 12, 10)
    ring_up = is_finger_extended(landmarks, 16, 14)
    little_up = is_finger_extended(landmarks, 20, 18)

    fingers = [
        index_up,
        middle_up,
        ring_up,
        little_up
    ]

    finger_count = sum(fingers)

    thumb_extended = is_thumb_extended(landmarks)

    # ======================================
    # THUMBS UP
    # ======================================

    thumb_tip = landmarks[4]
    thumb_ip = landmarks[3]

    thumb_pointing_up = (
        thumb_tip["y"] < thumb_ip["y"] - 0.04
    )

    if (
        thumb_extended
        and thumb_pointing_up
        and finger_count == 0
    ):
        return "THUMBS_UP"

    # ======================================
    # OPEN PALM
    # ======================================

    if finger_count == 4:
        return "OPEN_PALM"

    # ======================================
    # FIST
    # ======================================

    if finger_count == 0:
        return "FIST"

    # ======================================
    # INDEX FINGER
    # ======================================

    if index_up and finger_count == 1:
        return "INDEX_UP"

    # ======================================
    # TWO FINGERS
    # ======================================

    if index_up and middle_up and finger_count == 2:
        return "TWO_FINGERS"

    # ======================================
    # THREE FINGERS
    # ======================================

    if finger_count == 3:

        extended_tips = [
            (8, 6, index_up),
            (12, 10, middle_up),
            (16, 14, ring_up),
            (20, 18, little_up)
        ]

        directions = [
            landmarks[tip]["y"] - landmarks[pip]["y"]
            for tip, pip, extended in extended_tips
            if extended
        ]

        if len(directions) == 3:

            average_direction = sum(directions) / 3

            if average_direction < -0.03:
                return "THREE_FINGERS_UP"

            if average_direction > 0.03:
                return "THREE_FINGERS_DOWN"

    return "UNKNOWN"


# ==========================================
# TEST MODULE
# ==========================================

if __name__ == "__main__":

    print("Gesture recognition module loaded successfully.")

    print("Supported gestures:")
    print("1. OPEN_PALM")
    print("2. INDEX_UP")
    print("3. TWO_FINGERS")
    print("4. THUMBS_UP")
    print("5. FIST")
    print("6. THREE_FINGERS_UP")
