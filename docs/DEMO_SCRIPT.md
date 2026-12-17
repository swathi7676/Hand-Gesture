# Project GESTURE: Current-Build Demo

## What this demo shows

This walkthrough demonstrates the current Streamlit page and its safe Start
and Stop feedback. Webcam access, gesture recognition, and presentation
control are not connected, so this is not a working gesture-navigation demo.

## Before the demo

1. Open a terminal in the project directory.
2. Activate the project's virtual environment if you have one.
3. Start the interface:

   ```powershell
   python -m streamlit run app.py
   ```

4. Open the local URL printed by Streamlit in your browser.

Do not open a presentation expecting this app to control it. The app does not
request camera access or capture camera frames.

## Walkthrough

### 1. Introduce the page

Say: “This is the current Project GESTURE interface. It shows where camera,
gesture, and action status will appear, but those features are not connected.”

Point out the initial statuses:

- Camera: **Not connected**
- Gesture: **Waiting**
- Action: **Idle**

### 2. Demonstrate Start feedback

1. Select **Start**.
2. Confirm that the page displays: “Camera access is not available because
   camera support is not connected.”

Say: “Start currently demonstrates a safe unavailable-camera message. It does
not open the webcam, detect a gesture, or perform an action.”

### 3. Explain the current gesture/action limit

Say: “The backend contains example mappings for `swipe_right` to
`next_slide`, `swipe_left` to `previous_slide`, and `open_palm` to
`pause_demo`. No camera recognition feeds these mappings, and approved
actions are not executed because presentation software is not connected.”

Do not perform gestures as if the app can recognize them. Do not claim that a
slide changed because of Project GESTURE.

### 4. Use the fallback for an actual presentation

If the group needs to move through slides, switch to the presentation
application and use its normal keyboard controls. Explain that this is a
manual fallback, not a Project GESTURE action. If no presentation is needed,
continue with the status-page explanation instead.

### 5. Demonstrate Stop and finish

1. Return to Project GESTURE and select **Stop**.
2. Confirm that the page says: “No camera is active.”

Say: “Stop confirms that the app has no active camera session to end.”

When finished, stop Streamlit in the terminal with **Ctrl+C**.

## Expected results

- The page starts with Camera **Not connected**, Gesture **Waiting**, and
  Action **Idle**.
- **Start** shows the unavailable-camera message; no camera permission is
  requested.
- No gesture is detected and no presentation action runs.
- **Stop** reports that no camera is active.

If the interface does not load, check that the terminal is in the project
directory, the virtual environment is active, and the declared dependencies
are installed. Do not troubleshoot this demo by enabling camera access; camera
recognition is not implemented in the current build.