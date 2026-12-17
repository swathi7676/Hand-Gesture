# Project GESTURE

Project GESTURE is a local prototype for a hand-gesture interface. The current
build includes a Streamlit status page, a FastAPI service, and local SQLite
utilities. **Webcam recognition and presentation control are not connected or
working.**

## What works today

### Implemented

- The Streamlit page shows camera, gesture, and action status, with visible
  Start and Stop controls. Start reports that camera support is unavailable;
  neither control starts a camera.
- The FastAPI service provides health, chat/history, document metadata, and
  evaluation endpoints.
- SQLite stores conversations, messages, and document metadata in a local
  `gesture.db` file. The API creates the database when it starts.
- Document upload accepts UTF-8 `.txt` and `.md` files up to 1 MiB. The API
  returns metadata only; uploaded document text is not stored in the database.
- Local RAG utilities can split text into chunks and search stored chunks by
  keywords. They are standalone functions, not connected to upload or chat.
- The backend maps the labels `swipe_right`, `swipe_left`, and `open_palm` to
  `next_slide`, `previous_slide`, and `pause_demo`. The action allowlist and
  confirmation check are implemented, but confirmed actions return
  `approved_not_executed`.
- The evaluation endpoint runs deterministic checks for two unsafe-action
  cases. It does not evaluate natural-language answers or model quality.

### Placeholders

- The Streamlit camera, gesture, and action statuses are display placeholders.
- Start and Stop are safe UI placeholders. Start displays an unavailable-camera
  message; Stop reports that no camera is active.
- `ai.py` checks whether `AI_API_KEY` and `AI_MODEL` are present in the process
  environment. It does not call an AI provider.
- Gesture-to-action mappings are available in backend code, but they are not
  driven by recognized gestures.

### Not connected

- The app does not access the webcam or recognize gestures. OpenCV and
  MediaPipe are listed dependencies, but neither is connected to the current
  interface.
- No AI model is configured or connected. `POST /chat` saves the user message
  and returns `ai_not_configured`; it does not generate an answer.
- Document upload does not create RAG chunks. There is no API route for
  document search, and the standalone retrieval utility is not connected to
  chat.
- No action controls presentation software or executes an operating-system
  command.
- Six of the eight evaluation cases are marked `not_evaluated` because there
  is no natural-language response generator.

## Screenshot

These genuine captures show the running Streamlit page before and after
pressing Start. The camera remains disconnected; pressing Start only displays
the safe unavailable-camera message.

![Project GESTURE Streamlit page](docs/screenshots/app_home.png)

![Camera support unavailable after pressing Start](docs/screenshots/camera-unavailable.png)

## Requirements and installation

- Python 3.10 or newer
- A local Windows PowerShell, macOS, or Linux terminal

From the project directory, create and activate a virtual environment, then
install the packages already listed in `requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

In macOS or Linux, activate the environment with:

```sh
source .venv/bin/activate
```

The dependency list includes Streamlit, FastAPI, Uvicorn, OpenCV, and
MediaPipe. OpenCV and MediaPipe are not currently used by the app's camera
controls.

## AI configuration status

The optional names in `.env.example` are placeholders. The current
configuration check reads `AI_API_KEY` and `AI_MODEL` from the process
environment only; it does not load a `.env` file. Run the check with:

```powershell
python ai.py
```

With neither variable set, it prints `AI configuration is not set.` This check
does not validate credentials or make a network request. Even if both
variables are set, the current chat endpoint does not use them. Do not put
secrets in source control or share them in logs.

## Run the application

Start the Streamlit interface from the project directory:

```powershell
python -m streamlit run app.py
```

To run the API as well, open a second terminal in the project directory,
activate the same virtual environment, and run:

```powershell
python -m uvicorn backend.api:app --reload --host 127.0.0.1 --port 8000
```

The UI and API run independently; the Streamlit page does not call the API.
Keep the API bound to `127.0.0.1` for local use. Stop either process with
`Ctrl+C`.

## API

The examples below assume the API is running at `http://127.0.0.1:8000`.
Interactive API documentation is available at
[`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs).

| Method and path | Current behavior |
| --- | --- |
| `GET /health` | Returns `{"status":"healthy"}` when the API is running. |
| `POST /chat` | Accepts a JSON `message` and optional `conversation_id`; saves the user message and returns `ai_not_configured`. |
| `GET /history/{conversation_id}` | Returns a conversation's messages. A missing conversation returns HTTP 404; an existing conversation with no messages returns an empty list. |
| `POST /documents/upload?filename=sample.txt` | Reads raw request-body bytes. Accepts UTF-8 `.txt` or `.md` files up to 1 MiB and returns safe metadata. |
| `GET /documents` | Lists document IDs, filenames, content types, and sizes only. It does not return file paths or contents. |
| `POST /evaluate` | Runs deterministic unsafe-action checks and reports natural-language cases as `not_evaluated`. |

### Check health

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

### Submit a chat message and read its history

```powershell
$chat = Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/chat `
  -ContentType 'application/json' `
  -Body '{"message":"What is Project GESTURE?"}'

$chat
Invoke-RestMethod "http://127.0.0.1:8000/history/$($chat.conversation_id)"
```

The chat response includes a conversation ID and message ID, plus
`"status": "ai_not_configured"`. The saved history contains the submitted user
message; no assistant answer is produced.

### Upload and list a text document

Create a small sample file, then send its bytes as the request body. The
filename is a required query parameter; this endpoint does not accept a
multipart form upload.

```powershell
Set-Content -Path .\sample.txt -Value 'A local test document.' -Encoding utf8
curl.exe -X POST `
  'http://127.0.0.1:8000/documents/upload?filename=sample.txt' `
  -H 'Content-Type: text/plain' `
  --data-binary '@sample.txt'

Invoke-RestMethod http://127.0.0.1:8000/documents
```

Only `.txt` and `.md` extensions and valid UTF-8 content are accepted. Missing
or empty filenames, invalid UTF-8, unsupported types, and files over 1 MiB are
rejected. The uploaded text is not retained; only safe metadata is recorded.
Remove the sample file when finished.

### Run the local evaluation checks

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/evaluate
```

The current sample set has eight cases: two unsafe-action checks can pass or
fail, and six natural-language cases are `not_evaluated`. These results are
not evidence of AI quality, gesture recognition, or presentation control.

## Gesture and action limitations

The backend's current label mapping is:

| Label | Mapped action |
| --- | --- |
| `swipe_right` | `next_slide` |
| `swipe_left` | `previous_slide` |
| `open_palm` | `pause_demo` |

These are code-level mappings only; the app does not detect any of these
gestures. An allowed action must be confirmed, and confirmation only returns
`approved_not_executed` because no presentation-control target is connected.
No arbitrary commands are permitted or run.

## Troubleshooting

- **A Python module is missing:** activate the project virtual environment and
  install the declared dependencies with `python -m pip install -r
  requirements.txt`.
- **Port 8000 is already in use:** stop the other local service or choose a
  different API port, then use that port in the API URL examples.
- **The page says the camera is not connected:** this is the current expected
  behavior. The camera feature is not implemented; no camera permission is
  requested.
- **Chat returns `ai_not_configured`:** this is expected. No AI provider is
  connected, even if the configuration status check reports environment
  variables.
- **A document upload is rejected:** use a `.txt` or `.md` file encoded as
  UTF-8, smaller than or equal to 1 MiB, and provide its filename in the
  `filename` query parameter.
- **The API cannot use local storage:** check that the process can write to
  its current working directory. SQLite uses `gesture.db` in that directory;
  the database is local and is excluded from version control.

## Privacy and safe-use notes

The current UI does not start the webcam, capture frames, or save camera
images. The API stores conversation messages and document metadata locally.
Keep both the Streamlit interface and API on your own machine; this prototype
does not include authentication or a production deployment configuration.
