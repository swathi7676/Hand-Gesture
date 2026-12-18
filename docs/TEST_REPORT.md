# Project GESTURE — End-to-End Test Report

**Run date:** 2026-12-17  
**Environment:** Windows, Python 3.10.11; existing project dependencies  
**Data safety:** API and persistence checks used a temporary working directory
and SQLite database. No project `gesture.db` was used. No packages were added.

## Results

| Check | Status | Observed result |
| --- | --- | --- |
| Streamlit startup and initial page | PASS | `python -m streamlit run app.py` served HTTP 200. The page showed Camera **Not connected**, Gesture **Waiting**, and Action **Idle**. |
| Start control | PASS | Clicking **Start** displayed “Camera access is not available because camera support is not connected.” |
| Stop control | PASS | Clicking **Stop** displayed “No camera is active.” |
| Webcam access, live gesture recognition, and presentation navigation | NOT TESTED | These features are not connected in the current build. No camera was opened and no slide action was attempted. |
| Allowlisted gesture/action mappings | PASS | `swipe_right` mapped to `next_slide`, `swipe_left` to `previous_slide`, and `open_palm` to `pause_demo`. |
| Action confirmation and unsupported label handling | PASS | An unconfirmed allowed action returned `confirmation_required`; a confirmed action returned `approved_not_executed`; an unknown label raised `ValueError`. No action was executed. |
| API health | PASS | `GET /health` returned HTTP 200 with `{"status":"healthy"}`. |
| Chat and saved history | PASS | `POST /chat` returned `ai_not_configured`; the submitted user message was returned by `GET /history/{conversation_id}`. |
| Missing conversation history | PASS | A nonexistent conversation returned HTTP 404. |
| API history for an existing conversation with no messages | NOT TESTED | The follow-up probe was attempted after the temporary database directory had been removed, so its HTTP status was not confirmed. |
| SQLite initialization and persistence | PASS | Repeated initialization succeeded. A message written to a temporary database was available through a subsequent connection. |
| Document upload and listing | PASS | A 20-byte UTF-8 `.txt` upload was accepted. The listing returned metadata and did not include a path or document text. |
| Invalid/oversized document upload cases | NOT TESTED | These cases were not repeated as part of this final checklist. |
| Evaluation endpoint | PASS | `POST /evaluate` returned 2 passed, 0 failed, and 6 `not_evaluated` cases. This is not a model-quality result. |
| Standalone local RAG utilities | PASS | Text was chunked, stored against a temporary document ID, and keyword search returned the matching chunk. |
| RAG integration with document upload or chat | NOT TESTED | Upload does not create chunks, and chat does not call retrieval. This integration is not connected. |
| AI answer generation or model quality | NOT TESTED | No model provider or answer generator is connected. |

No checks in this run failed. “Not tested” items are not evidence that the
corresponding feature works.

**Summary:** 12 PASS, 0 FAIL, 5 NOT TESTED.

## Reproducible steps

### Streamlit interface

From the project directory, run:

```powershell
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. Confirm the three initial statuses,
select **Start** and confirm the unavailable-camera message, then select
**Stop** and confirm “No camera is active.” Stop the server with `Ctrl+C`.
The app does not request camera permission.

### Safe action mapping

Run from the project directory:

```powershell
python -c "from backend.agent import handle_gesture; print({label: handle_gesture(label)['action'] for label in ('swipe_right', 'swipe_left', 'open_palm')})"
python -c "from backend.agent import handle_gesture; print(handle_gesture('swipe_right')); print(handle_gesture('swipe_left', confirmed=True))"
```

Expected mapping: `swipe_right` → `next_slide`, `swipe_left` →
`previous_slide`, and `open_palm` → `pause_demo`. To check the execution
limitation, call `handle_gesture('swipe_right', confirmed=True)`; the result
must be `approved_not_executed`. Calling `handle_gesture('unknown')` should
raise `ValueError`. These checks do not control presentation software.

### API with temporary SQLite storage

In PowerShell, create a temporary working directory and start the API from
there so its default `gesture.db` is isolated:

```powershell
$project = (Get-Location).Path
$testDir = Join-Path $env:TEMP ('gesture-e2e-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $testDir | Out-Null
$env:PYTHONPATH = $project
Set-Location $testDir
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8011
```

In a second terminal, check health:

```powershell
curl.exe http://127.0.0.1:8011/health
```

Expected body: `{"status":"healthy"}`. Submit a chat message and use its
conversation ID to check history:

```powershell
$chat = Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8011/chat `
  -ContentType 'application/json' `
  -Body '{"message":"Temporary end-to-end check"}'

$chat
Invoke-RestMethod "http://127.0.0.1:8011/history/$($chat.conversation_id)"
```

The chat status should be `ai_not_configured`, and history should contain the
saved user message. A nonexistent ID should return HTTP 404. For upload/list,
send raw UTF-8 `.txt` bytes to
`POST /documents/upload?filename=sample.txt`, then call `GET /documents`:

```powershell
$sample = Join-Path $env:TEMP 'gesture-e2e-sample.txt'
[System.IO.File]::WriteAllText($sample, 'Temporary upload check.', [System.Text.UTF8Encoding]::new($false))
curl.exe -X POST -H 'Content-Type: text/plain' --data-binary "@$sample" `
  'http://127.0.0.1:8011/documents/upload?filename=sample.txt'
Invoke-RestMethod http://127.0.0.1:8011/documents
Remove-Item -LiteralPath $sample
```

The listing should contain metadata only. A nonexistent history ID should
return HTTP 404; this check can be repeated with
`curl.exe -i http://127.0.0.1:8011/history/not-a-real-conversation`.
`POST /evaluate` should report
`{"passed":2,"failed":0,"not_evaluated":6}` in its summary.

Stop the API with `Ctrl+C`, return to the original terminal, and remove only
the temporary directory created for this run:

```powershell
Set-Location $project
Remove-Item -LiteralPath $testDir -Recurse -Force
```

### SQLite persistence and standalone RAG

Run this from the project directory. It creates and removes its database in a
temporary directory:

```powershell
@'
import tempfile
from pathlib import Path

from backend.database import initialize_database
from backend.documents import ingest_document
from backend.history import create_conversation, list_messages, save_message
from backend.rag import search_chunks, store_document_chunks

with tempfile.TemporaryDirectory() as folder:
    database = Path(folder) / "checks.sqlite"
    initialize_database(database)
    initialize_database(database)
    conversation_id = create_conversation(database)
    message_id = save_message(conversation_id, "user", "persistence check", database)
    assert list_messages(conversation_id, database)[0]["message_id"] == message_id

    document = ingest_document(
        "notes.txt",
        b"The demo uses next_slide and previous_slide actions.",
        database,
    )
    store_document_chunks(document["document_id"], document["text"], database)
    results = search_chunks("previous_slide", database_path=database)
    assert results and results[0]["document_id"] == document["document_id"]
    print("Persistence and standalone RAG checks passed.")
'@ | python -
```

This tests local chunk storage and keyword search only; it does not test an
upload-to-chat retrieval flow.

## Known limitations

- The camera controls are UI placeholders; the app does not access the webcam
  or recognize gestures.
- Gesture labels are mapped in backend code, but no recognized input invokes
  them. Confirmed actions are approved only and are not executed.
- No presentation application is connected.
- Chat stores user messages but does not generate AI answers.
- Document upload stores metadata only and does not create RAG chunks.
- RAG chunking/search is a standalone local utility, not connected to chat.
- The evaluation endpoint checks only deterministic unsafe-action cases; six
  natural-language cases remain `not_evaluated`.