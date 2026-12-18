
import streamlit as st
import av
import cv2

from streamlit_webrtc import (
    webrtc_streamer,
    VideoProcessorBase,
    WebRtcMode
)

st.set_page_config(page_title="Gesture Camera Test")

st.title("HAND GESTURE - Camera Test")

class CameraProcessor(VideoProcessorBase):

    def recv(self, frame):
        image = frame.to_ndarray(format="bgr24")

        cv2.putText(
            image,
            "Camera Connected",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        return av.VideoFrame.from_ndarray(
            image,
            format="bgr24"
        )

webrtc_streamer(
    key="gesture-camera",
    mode=WebRtcMode.SENDRECV,
    video_processor_factory=CameraProcessor,
    media_stream_constraints={
        "video": True,
        "audio": False
    },
    async_processing=True
)
