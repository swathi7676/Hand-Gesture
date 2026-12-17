import streamlit as st

from backend.service import get_safe_error_message


st.set_page_config(page_title="Project GESTURE", layout="centered")

st.title("Project GESTURE")
st.caption(
    "Navigate presentation slides with hand gestures when camera support is "
    "available."
)

status_columns = st.columns(3)

with status_columns[0]:
    st.subheader("Camera")
    st.warning("Not connected")
    st.caption("Camera access has not been started.")

with status_columns[1]:
    st.subheader("Gesture")
    st.info("Waiting")
    st.caption("No gesture has been detected.")

with status_columns[2]:
    st.subheader("Action")
    st.info("Idle")
    st.caption("No action has been performed.")

st.subheader("Controls")
st.caption("Camera and gesture recognition are not connected yet.")

start_column, stop_column = st.columns(2)

with start_column:
    if st.button(
        "Start",
        type="primary",
        use_container_width=True,
        help="Camera access is not available in this version.",
    ):
        st.error(get_safe_error_message("camera_unavailable"))

with stop_column:
    if st.button(
        "Stop",
        type="secondary",
        use_container_width=True,
        help="Stop control is visible; no camera is currently active.",
    ):
        st.info("No camera is active.")