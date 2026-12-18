
import cv2

from camera import open_camera, read_frame, release_camera
from hand_detection import initialize_hand_detector, detect_hands


def main():
    camera = None
    detector = None

    try:
        # Step 1: Initialize hand detector
        print("Loading hand detector...")
        detector = initialize_hand_detector()
        print("Hand detector loaded successfully!")

        # Step 2: Open webcam
        print("Opening webcam...")
        camera = open_camera()
        print("Webcam opened successfully!")

        print("\nShow your hand in front of the camera.")
        print("Press Q to exit.\n")

        # Step 3: Live hand detection
        while True:

            # Correct return order: frame, success
            frame, success = read_frame(camera)

            if not success or frame is None:
                print("\nCould not read webcam frame.")
                break

            # Detect hands
            hands = detect_hands(detector, frame)

            # Display number of detected hands
            cv2.putText(
                frame,
                f"Hands Detected: {len(hands)}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            # Draw 21 landmarks for each detected hand
            for hand_index, landmarks in enumerate(hands):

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

                # Display landmark count
                cv2.putText(
                    frame,
                    f"Hand {hand_index + 1}: {len(landmarks)} points",
                    (20, 80 + hand_index * 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 0, 0),
                    2
                )

            # Show camera window
            cv2.imshow("PROJECT GESTURE - Hand Detection", frame)

            # Print detection status
            print(
                f"\rHands detected: {len(hands)}",
                end="",
                flush=True
            )

            # Exit when Q is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except Exception as error:
        print("\nError:", error)

    finally:
        # Release webcam
        if camera is not None:
            release_camera(camera)

        # Close MediaPipe detector
        if detector is not None:
            detector.close()

        # Close OpenCV windows
        cv2.destroyAllWindows()

        print("\n\nCamera and detector closed.")


if __name__ == "__main__":
    main()
