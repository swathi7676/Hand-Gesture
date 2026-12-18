import logging
import os
import queue
import threading
import time

import av
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
from streamlit_webrtc import WebRtcMode, webrtc_streamer

from backend.gesture_recognition import recognize_gesture
from backend.hand_detection import (
    close_hand_detector,
    detect_hands,
    initialize_hand_detector,
)
from backend.presentation_control import next_slide, previous_slide


st.set_page_config(page_title="Project GESTURE", layout="centered")

logger = logging.getLogger(__name__)

GESTURE_NAMES = {
    "OPEN_PALM": "Open Palm",
    "INDEX_UP": "Index Finger",
    "TWO_FINGERS": "Two Fingers",
    "THUMBS_UP": "Thumbs Up",
    "FIST": "Fist",
    "THREE_FINGERS_UP": "Three Fingers Up",
    "THREE_FINGERS_DOWN": "Three Fingers Down",
    "UNKNOWN": "Unknown",
}

SLIDE_ACTIONS = {
    "INDEX_UP": "next_slide",
    "TWO_FINGERS": "previous_slide",
}

LOCAL_ACTIONS = {
    "next_slide": next_slide,
    "previous_slide": previous_slide,
}

STABLE_FRAMES = 10
COOLDOWN_SECONDS = 1.2
NO_HAND_RESET_FRAMES = 8
VIDEO_TIMEOUT_SECONDS = 5
CONNECT_TIMEOUT_SECONDS = 12


class GestureVideoProcessor:
    def __init__(self):
        self.detector = initialize_hand_detector()
        self.lock = threading.Lock()
        self.actions = queue.SimpleQueue()
        self.active = True
        self.started_at = time.monotonic()
        self.last_frame_at = None
        self.frames_received = 0
        self.processing_error = None
        self.current_gesture = "Waiting"
        self.last_action = "Idle"
        self.last_gesture = "UNKNOWN"
        self.stable_count = 0
        self.no_hand_count = 0
        self.gesture_triggered = False
        self.last_action_time = 0.0

    def process_frame(self, video_frame):
        try:
            image = video_frame.to_ndarray(format="bgr24")

            with self.lock:
                if not self.active:
                    return video_frame

                self.frames_received += 1
                self.last_frame_at = time.monotonic()

                hands = detect_hands(image, self.detector)
                if hands:
                    gesture = recognize_gesture(hands[0])
                    self.no_hand_count = 0

                    if gesture == self.last_gesture:
                        self.stable_count += 1
                    else:
                        self.last_gesture = gesture
                        self.stable_count = 1
                        self.gesture_triggered = False

                    if (
                        gesture != "UNKNOWN"
                        and self.stable_count >= STABLE_FRAMES
                        and not self.gesture_triggered
                    ):
                        action = SLIDE_ACTIONS.get(gesture)
                        now = time.monotonic()
                        if (
                            action is not None
                            and now - self.last_action_time >= COOLDOWN_SECONDS
                        ):
                            self.actions.put((gesture, action))
                            self.last_action_time = now

                        self.gesture_triggered = True
                else:
                    gesture = "UNKNOWN"
                    self.no_hand_count += 1
                    if self.no_hand_count >= NO_HAND_RESET_FRAMES:
                        self.last_gesture = "UNKNOWN"
                        self.stable_count = 0
                        self.gesture_triggered = False

                self.current_gesture = (
                    GESTURE_NAMES.get(gesture, "Unknown")
                    if hands
                    else "No hand detected"
                )
                self.processing_error = None

            return av.VideoFrame.from_ndarray(image, format="bgr24")
        except Exception:
            logger.exception("WebRTC video frame processing failed")
            with self.lock:
                self.processing_error = (
                    "Gesture processing failed. Stop and restart the camera."
                )
                self.current_gesture = "Processing error"
            return video_frame

    def close(self):
        with self.lock:
            if self.active:
                self.active = False
                close_hand_detector(self.detector)

    def record_action(self, message):
        with self.lock:
            self.last_action = message

    def snapshot(self):
        with self.lock:
            return {
                "frames_received": self.frames_received,
                "last_frame_at": self.last_frame_at,
                "started_at": self.started_at,
                "current_gesture": self.current_gesture,
                "last_action": self.last_action,
                "processing_error": self.processing_error,
            }


def get_setting(name):
    value = os.environ.get(name)
    if value:
        return value

    try:
        return st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return None


def get_rtc_configuration():
    ice_servers = [
        {"urls": ["stun:stun.l.google.com:19302"]},
    ]

    turn_url = get_setting("TURN_SERVER_URL")
    turn_username = get_setting("TURN_SERVER_USERNAME")
    turn_credential = get_setting("TURN_SERVER_CREDENTIAL")

    if any((turn_url, turn_username, turn_credential)):
        if not all((turn_url, turn_username, turn_credential)):
            raise ValueError(
                "Configure TURN_SERVER_URL, TURN_SERVER_USERNAME, and "
                "TURN_SERVER_CREDENTIAL together."
            )
        ice_servers.append(
            {
                "urls": [turn_url],
                "username": turn_username,
                "credential": turn_credential,
            }
        )

    return {"iceServers": ice_servers}


def process_pending_actions(processor):
    while True:
        try:
            gesture, action = processor.actions.get_nowait()
        except queue.Empty:
            break

        gesture_name = GESTURE_NAMES.get(gesture, "Unknown")
        if os.name != "nt":
            message = (
                f"{gesture_name} detected. Presentation controls are only "
                "available when running locally on Windows."
            )
        else:
            try:
                message = LOCAL_ACTIONS[action]()
            except Exception:
                logger.exception("Presentation navigation action failed")
                message = (
                    "Could not control the presentation. Make sure a "
                    "presentation is open and try again."
                )

        processor.record_action(message)


@st.fragment(run_every=0.25)
def render_status():
    processor = st.session_state.get("gesture_processor")
    camera_error = st.session_state.get("camera_error")

    camera_message = "Camera access has not been started."
    camera_connected = False
    gesture_message = "No gesture has been detected."
    gesture_name = "Waiting"
    action_name = "Idle"
    processing_error = None

    if processor is not None:
        process_pending_actions(processor)
        snapshot = processor.snapshot()
        now = time.monotonic()
        last_frame_at = snapshot["last_frame_at"]

        if last_frame_at is not None and now - last_frame_at <= VIDEO_TIMEOUT_SECONDS:
            camera_connected = True
            camera_message = "Receiving browser video."
        elif last_frame_at is not None:
            camera_message = (
                "Video stream interrupted. Check camera access and network "
                "connectivity."
            )
        elif now - snapshot["started_at"] < CONNECT_TIMEOUT_SECONDS:
            camera_message = "Waiting for browser camera permission and video."
        else:
            camera_message = (
                "No video received. Check browser camera permission, camera "
                "availability, browser compatibility, and WebRTC/STUN/TURN "
                "network access."
            )

        gesture_name = snapshot["current_gesture"]
        gesture_message = (
            "Gesture recognition is active."
            if snapshot["frames_received"]
            else "Waiting for video frames."
        )
        action_name = snapshot["last_action"]
        processing_error = snapshot["processing_error"]

    status_columns = st.columns(3)

    with status_columns[0]:
        st.subheader("Camera")
        if camera_connected:
            st.success("Connected")
        else:
            st.warning("Not connected")
        st.caption(camera_message)

    with status_columns[1]:
        st.subheader("Gesture")
        if gesture_name == "Waiting":
            st.info("Waiting")
        else:
            st.info(gesture_name)
        st.caption(gesture_message)

    with status_columns[2]:
        st.subheader("Action")
        st.info(action_name)
        st.caption("Most recent presentation action.")

    if camera_error:
        st.error(camera_error)
    if processing_error:
        st.error(processing_error)


st.title("Project GESTURE")
st.caption("Navigate presentation slides with hand gestures.")

if "gesture_processor" not in st.session_state:
    st.session_state.gesture_processor = None
if "camera_error" not in st.session_state:
    st.session_state.camera_error = None
if "camera_requested" not in st.session_state:
    st.session_state.camera_requested = False
if "rtc_configuration" not in st.session_state:
    st.session_state.rtc_configuration = None

st.subheader("Controls")
st.caption("Start the camera to request browser access and begin gesture recognition.")

start_column, stop_column = st.columns(2)
camera_running = st.session_state.gesture_processor is not None

with start_column:
    start_clicked = st.button(
        "Start",
        type="primary",
        use_container_width=True,
        disabled=camera_running,
    )

with stop_column:
    stop_clicked = st.button(
        "Stop",
        type="secondary",
        use_container_width=True,
        disabled=not camera_running,
    )

if start_clicked:
    try:
        rtc_configuration = get_rtc_configuration()
        st.session_state.rtc_configuration = rtc_configuration
    except ValueError as error:
        st.session_state.gesture_processor = None
        st.session_state.camera_requested = False
        st.session_state.camera_error = str(error)
    else:
        try:
            processor = GestureVideoProcessor()
            st.session_state.gesture_processor = processor
            st.session_state.camera_requested = True
            st.session_state.camera_error = None
        except Exception:
            logger.exception("Could not initialize the hand detector")
            st.session_state.gesture_processor = None
            st.session_state.camera_requested = False
            st.session_state.camera_error = (
                "Gesture recognition could not start. Check the installed "
                "MediaPipe dependencies and restart the app."
            )

if stop_clicked:
    st.session_state.camera_requested = False
    st.session_state.camera_error = None

processor = st.session_state.gesture_processor
if processor is not None:
    try:
        webrtc_streamer(
            key="gesture-camera",
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=st.session_state.rtc_configuration,
            media_stream_constraints={"video": True, "audio": False},
            video_frame_callback=processor.process_frame,
            desired_playing_state=st.session_state.camera_requested,
            media_toggle_controls=False,
            async_processing=True,
        )
    except Exception:
        logger.exception("Could not start the WebRTC camera stream")
        st.session_state.camera_error = (
            "The browser video connection could not start. Check camera "
            "permission, browser support, and WebRTC network settings."
        )
        st.error(st.session_state.camera_error)
    finally:
        if stop_clicked:
            processor.close()
            st.session_state.gesture_processor = None
            st.session_state.rtc_configuration = None

render_status()
