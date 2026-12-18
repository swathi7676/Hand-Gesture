
import cv2
import time

from backend.camera import (
    open_camera,
    read_frame,
    release_camera
)

from backend.hand_detection import (
    initialize_hand_detector,
    detect_hands
)

from backend.gesture_recognition import recognize_gesture
from backend.action_tool import request_action


STABLE_FRAMES = 10
COOLDOWN_SECONDS = 1.2
NO_HAND_RESET_FRAMES = 8


ACTION_MAP = {
    # Spotify
    "OPEN_PALM": "spotify_play_pause",
    "INDEX_UP": "spotify_next_track",
    "TWO_FINGERS": "spotify_previous_track",

    # Volume
    "THUMBS_UP": "volume_increase",
    "FIST": "volume_decrease",

    # Brightness
    "THREE_FINGERS_UP": "brightness_increase",
}


def main():
    camera = None
    detector = None

    candidate_gesture = None
    stable_count = 0
    last_processed_gesture = None

    last_execution_time = 0
    no_hand_count = 0

    status_message = "Show your hand"

    try:
        print("Initializing hand detector...")
        detector = initialize_hand_detector()

        print("Opening webcam...")
        camera = open_camera()

        print("\nPROJECT GESTURE CONTROL")
        print("-----------------------")

        print("\nSPOTIFY")
        print("Index finger       : Next song")
        print("Two fingers        : Previous song")
        print("Open palm          : Play / Pause")

        print("\nVOLUME")
        print("Thumbs up          : Increase volume")
        print("Fist               : Decrease volume")

        print("\nBRIGHTNESS")
        print("Three fingers UP   : Increase brightness")
        print("Three fingers DOWN : No action")

        print("\nPress Q to exit.")

        while True:
            frame, success = read_frame(camera)

            if not success or frame is None:
                print("Camera frame unavailable.")
                break

            hands = detect_hands(detector, frame)

            if not hands:
                no_hand_count += 1
                candidate_gesture = None
                stable_count = 0

                if no_hand_count >= NO_HAND_RESET_FRAMES:
                    last_processed_gesture = None

                gesture = "NO HAND"

            else:
                no_hand_count = 0
                landmarks = hands[0]

                gesture = recognize_gesture(landmarks)

                if gesture == candidate_gesture:
                    stable_count += 1
                else:
                    candidate_gesture = gesture
                    stable_count = 1

                if (
                    stable_count >= STABLE_FRAMES
                    and gesture != last_processed_gesture
                ):
                    action = ACTION_MAP.get(gesture)

                    if action is not None:
                        current_time = time.monotonic()

                        if (
                            current_time - last_execution_time
                            >= COOLDOWN_SECONDS
                        ):
                            response = request_action(
                                action,
                                confirmed=True
                            )

                            print("Action:", response)
                            status_message = response["message"]

                            if response["status"] == "executed":
                                last_execution_time = current_time
                        else:
                            status_message = "Please wait for cooldown"

                        last_processed_gesture = gesture

                    elif gesture == "UNKNOWN":
                        status_message = "Gesture not recognized"
                        last_processed_gesture = None

                    else:
                        status_message = "No action assigned"
                        last_processed_gesture = gesture

                # Draw hand landmarks
                for point in landmarks:
                    x = int(point["x"] * frame.shape[1])
                    y = int(point["y"] * frame.shape[0])

                    cv2.circle(
                        frame,
                        (x, y),
                        5,
                        (0, 255, 0),
                        -1
                    )

            cv2.putText(
                frame,
                f"Gesture: {gesture}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 0, 0),
                2
            )

            cv2.putText(
                frame,
                f"Stable: {min(stable_count, STABLE_FRAMES)}/{STABLE_FRAMES}",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Status: {status_message[:45]}",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 255, 0),
                2
            )

            cv2.imshow("PROJECT GESTURE CONTROL", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except Exception as error:
        print("\nError:", error)

    finally:
        if camera is not None:
            release_camera(camera)

        if detector is not None:
            detector.close()

        cv2.destroyAllWindows()

        print("\nProject Gesture Control stopped.")


if __name__ == "__main__":
    main()
