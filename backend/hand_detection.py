
import cv2
import mediapipe as mp
import numpy as np


# ==========================================
# MEDIAPIPE INITIALIZATION
# ==========================================

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


# ==========================================
# INITIALIZE HAND DETECTOR
# ==========================================

def initialize_hand_detector():

    detector = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    )

    return detector


# ==========================================
# DETECT HANDS
# ==========================================

def detect_hands(frame, detector):

    if frame is None:
        return []

    if not isinstance(frame, np.ndarray):
        print("Invalid camera frame:", type(frame))
        return []

    if frame.size == 0:
        return []

    if frame.ndim != 3 or frame.shape[2] != 3:
        print("Invalid image dimensions:", frame.shape)
        return []

    try:

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # Improve processing performance
        rgb_frame.flags.writeable = False

        # Process image using MediaPipe
        results = detector.process(rgb_frame)

        rgb_frame.flags.writeable = True

        # Check whether hands are detected
        if not results.multi_hand_landmarks:
            return []

        detected_hands = []

        for hand_landmarks in results.multi_hand_landmarks:

            # Draw landmarks on original camera frame
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            # Extract exactly 21 landmark objects
            landmarks = hand_landmarks.landmark

            detected_hands.append(landmarks)

        return detected_hands

    except Exception as error:

        print("Hand detection error:", error)

        return []


# ==========================================
# CLOSE HAND DETECTOR
# ==========================================

def close_hand_detector(detector):

    if detector is not None:

        detector.close()


# ==========================================
# TEST MODULE
# ==========================================

if __name__ == "__main__":

    print("Hand detection module loaded successfully.")

    detector = initialize_hand_detector()

    print("MediaPipe hand detector initialized successfully.")

    close_hand_detector(detector)

    print("Hand detector closed successfully.")
