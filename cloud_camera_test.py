
import streamlit as st

from streamlit_webrtc import (
    webrtc_streamer,
    WebRtcMode
)

from backend.webrtc_camera import HandGestureProcessor


st.set_page_config(
    page_title="Hand Gesture Cloud Camera",
    page_icon="🖐️",
    layout="wide"
)

st.title("🖐️ Hand Gesture Control")
st.write("Cloud Webcam and Gesture Detection Test")

st.info(
    "Click START and allow camera permission in your browser."
)

rtc_configuration = {
    "iceServers": [
        {
            "urls": ["stun:stun.l.google.com:19302"]
        }
    ]
}

ctx = webrtc_streamer(
    key="hand-gesture-cloud",
    mode=WebRtcMode.SENDRECV,
    video_processor_factory=HandGestureProcessor,
    media_stream_constraints={
        "video": True,
        "audio": False
    },
    rtc_configuration=rtc_configuration,
    async_processing=True
)

if ctx.state.playing:
    st.success("WebRTC connection started.")
else:
    st.warning("Waiting for camera connection.")

st.divider()

st.subheader("Supported gestures")

st.markdown("""
- Open palm: Play / Pause
- Index finger: Next track / Screenshot
- Two fingers: Previous track
- Thumbs up: Increase volume
- Fist: Decrease volume
- Three fingers up: Increase brightness
""")

st.caption(
    "This is a cloud camera test. It detects gestures but "
    "does not execute Windows or Spotify actions."
)
