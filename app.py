import streamlit as st


st.set_page_config(page_title="Project GESTURE")

st.title("Project GESTURE")
st.write(
    "Use hand gestures to navigate presentation slides. Camera support and "
    "gesture recognition are not connected yet."
)

st.subheader("Camera status")
st.info("Camera is not connected. No camera access will be requested.")

start_column, stop_column = st.columns(2)

with start_column:
    if st.button("Start", use_container_width=True):
        st.info("Camera and gesture recognition are not implemented yet.")

with stop_column:
    if st.button("Stop", use_container_width=True):
        st.info("No camera is active.")