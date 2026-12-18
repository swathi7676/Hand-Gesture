
import cv2
import av
import mediapipe as mp

from streamlit_webrtc import VideoProcessorBase

from backend.hand_detection import (
    initialize_hand_detector,
    detect_hands,
    close_hand_detector
)

from backend.gesture_recognition import recognize_gesture


class HandGestureProcessor(VideoProcessorBase):

    def __init__(self):
        self.detector = initialize_hand_detector()
        self.current_gesture = "Waiting for hand"
        self.hand_detected = False

    def recv(self, frame):

        image = frame.to_ndarray(format="bgr24")

        # Mirror the camera image
        image = cv2.flip(image, 1)

        try:
            hands = detect_hands(image, self.detector)

            if hands:
                self.hand_detected = True
                self.current_gesture = recognize_gesture(hands[0])
            else:
                self.hand_detected = False
                self.current_gesture = "No hand detected"

        except Exception as error:
            self.current_gesture = "Detection error"
            print("Gesture error:", error)

        # Display detected gesture
        cv2.putText(
            image,
            "HAND GESTURE CONTROL",
            (15, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            image,
            "Gesture: " + self.current_gesture,
            (15, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 255),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )

    def __del__(self):
        if hasattr(self, "detector") and self.detector:
            close_hand_detector(self.detector)

