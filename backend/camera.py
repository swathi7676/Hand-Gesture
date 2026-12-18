
import cv2


# ==========================================
# OPEN WEBCAM
# ==========================================

def open_camera(camera_index=0):

    camera = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)

    if not camera.isOpened():

        print("ERROR: Cannot open webcam.")

        camera.release()

        return None

    # Set camera resolution
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    print("Camera opened successfully.")

    return camera


# ==========================================
# READ CAMERA FRAME
# ==========================================

def read_frame(camera):

    if camera is None:
        return False, None

    if not camera.isOpened():
        print("ERROR: Camera is not opened.")
        return False, None

    success, frame = camera.read()

    if not success or frame is None:

        print("ERROR: Cannot read camera frame.")

        return False, None

    return True, frame


# ==========================================
# RELEASE CAMERA
# ==========================================

def release_camera(camera):

    if camera is not None:

        camera.release()

        print("Camera released successfully.")


# ==========================================
# TEST CAMERA
# ==========================================

if __name__ == "__main__":

    camera = open_camera()

    if camera is not None:

        while True:

            success, frame = read_frame(camera)

            if not success:
                break

            cv2.imshow("Hand Gesture Camera Test", frame)

            # Press Q to stop camera test
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        release_camera(camera)

    cv2.destroyAllWindows()
