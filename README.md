# Project GESTURE

Project GESTURE is a local, webcam-based hand gesture interface that maps
recognized gestures to safe application actions. The first demo will navigate
presentation slides with previous-slide and next-slide gestures.

## Stack

- Python
- Streamlit for the local user interface
- FastAPI for the local API
- SQLite for local data storage
- OpenCV and MediaPipe for webcam access and gesture recognition

## Setup assumptions

- Python 3.10 or newer
- A webcam that the user can enable explicitly
- A local development environment
- No cloud deployment or external service is required for the first demo

Create and activate a virtual environment, then install the dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Planned run commands

Start the Streamlit interface:

```powershell
streamlit run app.py
```

Start the FastAPI service:

```powershell
uvicorn backend.api:app --reload
```

Stop either process with `Ctrl+C`.