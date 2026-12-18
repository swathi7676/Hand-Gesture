
import streamlit as st
import cv2
import time
import subprocess
import pyautogui
from datetime import datetime

from backend.camera import open_camera, read_frame, release_camera
from backend.hand_detection import (
    initialize_hand_detector,
    detect_hands,
    close_hand_detector
)
from backend.gesture_recognition import recognize_gesture
from backend.action_tool import request_action


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Hand Gesture Control",
    page_icon="🖐️",
    layout="wide"
)

st.title("🖐️ HAND GESTURE CONTROL")
st.write("Control applications using hand gestures.")
st.divider()


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "camera": None,
    "detector": None,
    "camera_running": False,
    "last_gesture": "UNKNOWN",
    "stable_count": 0,
    "last_action_time": 0.0,
    "no_hand_count": 0,
    "gesture_triggered": False,
    "message": "Start the camera to begin.",
    "last_action": "None",
    "detected_gesture": "Waiting...",
    "selected_mode": "Spotify Mode"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# GESTURE MAPPINGS
# ==========================================

SPOTIFY_ACTION_MAP = {
    "OPEN_PALM": "spotify_play_pause",
    "INDEX_UP": "spotify_next_track",
    "TWO_FINGERS": "spotify_previous_track",
    "THUMBS_UP": "volume_increase",
    "FIST": "volume_decrease",
    "THREE_FINGERS_UP": "brightness_increase"
}

WINDOWS_ACTION_MAP = {
    "OPEN_PALM": "windows_open",
    "INDEX_UP": "windows_screenshot"
}

GESTURE_NAMES = {
    "OPEN_PALM": "Open Palm",
    "INDEX_UP": "Index Finger",
    "TWO_FINGERS": "Two Fingers",
    "THUMBS_UP": "Thumbs Up",
    "FIST": "Fist",
    "THREE_FINGERS_UP": "Three Fingers Up",
    "UNKNOWN": "Unknown"
}


# ==========================================
# SPOTIFY ACCESS
# ==========================================

def open_spotify():

    try:
        subprocess.Popen(
            ["cmd", "/c", "start", "", "spotify:"],
            shell=False
        )

        return "Spotify launch requested."

    except Exception as error:
        return f"Spotify error: {error}"


# ==========================================
# WINDOWS ACTIONS
# ==========================================

def execute_windows_action(action):

    try:

        if action == "windows_open":

            subprocess.Popen("explorer.exe")

            return "File Explorer opened."

        elif action == "windows_screenshot":

            filename = datetime.now().strftime(
                "screenshot_%Y%m%d_%H%M%S.png"
            )

            pyautogui.screenshot().save(filename)

            return f"Screenshot saved: {filename}"

    except Exception as error:

        return f"Windows action error: {error}"

    return "No action assigned."


# ==========================================
# SELECT APPLICATION MODE
# ==========================================

st.subheader("🎯 Select Application")

st.radio(
    "Choose your application",
    ["Spotify Mode", "Windows Mode"],
    horizontal=True,
    key="selected_mode"
)


# ==========================================
# SPOTIFY ACCESS
# ==========================================

if st.session_state.selected_mode == "Spotify Mode":

    st.subheader("🎵 Spotify Access")

    if st.button("▶ Open Spotify", use_container_width=True):
        st.info(open_spotify())


# ==========================================
# CAMERA CONTROLS
# ==========================================

st.divider()
st.subheader("📷 Camera Control")

col1, col2 = st.columns(2)

with col1:
    start_button = st.button(
        "▶ Start Camera",
        use_container_width=True
    )

with col2:
    stop_button = st.button(
        "■ Stop Camera",
        use_container_width=True
    )


# ==========================================
# START CAMERA
# ==========================================

if start_button:

    # Release any previous camera
    if st.session_state.camera is not None:
        release_camera(st.session_state.camera)

    if st.session_state.detector is not None:
        close_hand_detector(st.session_state.detector)

    st.session_state.camera = None
    st.session_state.detector = None

    try:

        camera = open_camera()

        if camera is None:
            raise RuntimeError("Unable to open webcam.")

        detector = initialize_hand_detector()

        st.session_state.camera = camera
        st.session_state.detector = detector
        st.session_state.camera_running = True

        st.session_state.last_gesture = "UNKNOWN"
        st.session_state.stable_count = 0
        st.session_state.no_hand_count = 0
        st.session_state.gesture_triggered = False

        st.session_state.message = "Camera started successfully."

    except Exception as error:

        if st.session_state.camera is not None:
            release_camera(st.session_state.camera)

        if st.session_state.detector is not None:
            close_hand_detector(st.session_state.detector)

        st.session_state.camera = None
        st.session_state.detector = None
        st.session_state.camera_running = False

        st.session_state.message = f"Camera error: {error}"


# ==========================================
# STOP CAMERA
# ==========================================

if stop_button:

    if st.session_state.camera is not None:
        release_camera(st.session_state.camera)

    if st.session_state.detector is not None:
        close_hand_detector(st.session_state.detector)

    st.session_state.camera = None
    st.session_state.detector = None
    st.session_state.camera_running = False

    st.session_state.last_gesture = "UNKNOWN"
    st.session_state.stable_count = 0
    st.session_state.no_hand_count = 0
    st.session_state.gesture_triggered = False

    st.session_state.detected_gesture = "Waiting..."
    st.session_state.message = "Camera stopped."


# ==========================================
# LIVE CAMERA DISPLAY
# ==========================================

st.divider()
st.subheader("📹 Live Camera")

video_placeholder = st.empty()
gesture_placeholder = st.empty()
action_placeholder = st.empty()
status_placeholder = st.empty()


# ==========================================
# CAMERA PROCESSING
# ==========================================

@st.fragment(run_every=0.15)
def camera_display():

    if not st.session_state.camera_running:
        return

    camera = st.session_state.camera
    detector = st.session_state.detector

    if camera is None or detector is None:
        status_placeholder.error(
            "Camera or detector not initialized."
        )
        return

    # Read camera frame
    try:

        success, frame = read_frame(camera)

        if not success or frame is None:
            status_placeholder.warning(
                "Unable to read camera frame."
            )
            return

    except Exception as error:

        status_placeholder.error(
            f"Camera error: {error}"
        )
        return

    # Detect hands
    try:

        hands = detect_hands(frame, detector)

    except Exception as error:

        status_placeholder.error(
            f"Hand detection error: {error}"
        )
        return

    current_gesture = "UNKNOWN"

    # ======================================
    # GESTURE RECOGNITION
    # ======================================

    if hands and len(hands) > 0:

        landmarks = hands[0]

        try:

            current_gesture = recognize_gesture(landmarks)

        except Exception as error:

            status_placeholder.error(
                f"Gesture recognition error: {error}"
            )
            return

        st.session_state.no_hand_count = 0

        if current_gesture == st.session_state.last_gesture:

            st.session_state.stable_count += 1

        else:

            st.session_state.last_gesture = current_gesture
            st.session_state.stable_count = 1
            st.session_state.gesture_triggered = False

        # ==================================
        # STABLE GESTURE ACTION
        # ==================================

        if (
            current_gesture != "UNKNOWN"
            and st.session_state.stable_count >= 10
            and not st.session_state.gesture_triggered
        ):

            current_time = time.time()

            if (
                current_time - st.session_state.last_action_time
                >= 1.2
            ):

                selected_mode = st.session_state.selected_mode

                if selected_mode == "Spotify Mode":
                    action_map = SPOTIFY_ACTION_MAP
                else:
                    action_map = WINDOWS_ACTION_MAP

                action = action_map.get(current_gesture)

                if action:

                    if selected_mode == "Windows Mode":

                        result = execute_windows_action(action)

                        st.session_state.last_action = result
                        st.session_state.message = result

                    else:

                        result = request_action(
                            action,
                            confirmed=True
                        )

                        st.session_state.last_action = (
                            result.get("message", str(result))
                        )

                        if result.get("status") == "executed":
                            st.session_state.message = (
                                result.get("message", "Action executed.")
                            )
                        else:
                            st.session_state.message = (
                                result.get("message", "Action failed.")
                            )

                    st.session_state.last_action_time = current_time

                else:

                    st.session_state.message = (
                        "No action assigned to this gesture."
                    )

                st.session_state.gesture_triggered = True

    else:

        st.session_state.no_hand_count += 1

        if st.session_state.no_hand_count >= 8:

            st.session_state.last_gesture = "UNKNOWN"
            st.session_state.stable_count = 0
            st.session_state.gesture_triggered = False

    # ======================================
    # DISPLAY CAMERA
    # ======================================

    rgb_frame = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    video_placeholder.image(
        rgb_frame,
        channels="RGB",
        use_container_width=True
    )

    # ======================================
    # DISPLAY GESTURE AND STATUS
    # ======================================

    gesture_name = GESTURE_NAMES.get(
        current_gesture,
        "Unknown"
    )

    st.session_state.detected_gesture = gesture_name

    gesture_placeholder.info(
        f"Detected Gesture: {gesture_name}"
    )

    action_placeholder.write(
        f"Last Action: {st.session_state.last_action}"
    )

    status_placeholder.write(
        st.session_state.message
    )


# ==========================================
# RUN CAMERA
# ==========================================

camera_display()


# ==========================================
# GESTURE INSTRUCTIONS
# ==========================================

st.divider()
st.subheader("📖 Gesture Instructions")

if st.session_state.selected_mode == "Spotify Mode":

    gesture_data = [
        ("OPEN_PALM", "Play / Pause"),
        ("INDEX_UP", "Next Track"),
        ("TWO_FINGERS", "Previous Track"),
        ("THUMBS_UP", "Increase Volume"),
        ("FIST", "Decrease Volume"),
        ("THREE_FINGERS_UP", "Increase Brightness")
    ]

else:

    gesture_data = [
        ("OPEN_PALM", "Open File Explorer"),
        ("INDEX_UP", "Take Screenshot"),
        ("FIST", "No Action")
    ]

for gesture, action in gesture_data:

    with st.container(border=True):

        gesture_col, action_col = st.columns([1, 2])

        with gesture_col:
            st.write(GESTURE_NAMES[gesture])

        with action_col:
            st.write(action)


# ==========================================
# WINDOWS MANUAL CONTROLS
# ==========================================

if st.session_state.selected_mode == "Windows Mode":

    st.divider()
    st.subheader("🖥️ Windows Controls")

    win_col1, win_col2 = st.columns(2)

    with win_col1:

        if st.button("Open File Explorer", use_container_width=True):

            try:
                subprocess.Popen("explorer.exe")
                st.success("File Explorer opened.")

            except Exception as error:
                st.error(str(error))

    with win_col2:

        if st.button("Take Screenshot", use_container_width=True):

            try:

                filename = datetime.now().strftime(
                    "screenshot_%Y%m%d_%H%M%S.png"
                )

                pyautogui.screenshot().save(filename)

                st.success(f"Screenshot saved: {filename}")

            except Exception as error:
                st.error(str(error))


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "HAND GESTURE CONTROL | Windows Close feature disabled."
)
