
import cv2

from camera import open_camera, read_frame, release_camera
from hand_detection import initialize_hand_detector, detect_hands
from gesture_recognition import recognize_gesture


def print_diagnostics(landmarks, gesture):
    """Print important hand landmark coordinates."""

    print("\n--- HAND DIAGNOSTICS ---")

    landmark_ids = [
        1, 2, 3, 4,
        5, 6, 8,
        10, 12,
        14, 16,
        18, 20
    ]

    for index in landmark_ids:
        point = landmarks[index]

        print(
            f"Landmark {index}: "
            f"x={point['x']:.3f}, "
            f"y={point['y']:.3f}, "
            f"z={point['z']:.3f}"
        )

    print("Recognized gesture:", gesture)
    print("------------------------")


def main():

    camera = None
    detector = None

    try:
        print("Loading hand detector...")
        detector = initialize_hand_detector()

        print("Opening webcam...")
        camera = open_camera()

        print("\nLive gesture testing started!")
        print("Show your hand clearly.")
        print("Try thumbs up, fist, open palm and other gestures.")
        print("Press Q to exit.\n")

        last_gesture = None

        while True:

            # Read webcam frame
            frame, success = read_frame(camera)

            if not success or frame is None:
                print("Camera frame unavailable.")
                break

            # Detect hands
            hands = detect_hands(detector, frame)

            if len(hands) == 0:
                cv2.putText(
                    frame,
                    "Show your hand",
                    (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2
                )

            # Process each detected hand
            for hand_index, landmarks in enumerate(hands):

                # Recognize gesture
                gesture = recognize_gesture(landmarks)

                # Draw landmarks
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

                # Display gesture
                cv2.putText(
                    frame,
                    f"Gesture: {gesture}",
                    (20, 50 + hand_index * 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9,
                    (255, 0, 0),
                    2
                )

                # Print diagnostics when gesture changes
                if gesture != last_gesture:
                    print_diagnostics(landmarks, gesture)
                    last_gesture = gesture

            # Display webcam
            cv2.imshow(
                "PROJECT GESTURE - Diagnostic Test",
                frame
            )

            # Exit using Q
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

        print("\nCamera and detector closed.")


if __name__ == "__main__":
    main()
