# Project GESTURE — Build Prompts

Use these prompts **one at a time** with the coding agent. Do not paste the entire list as one implementation request. The agent must stop after each prompt, explain its changes, and wait for approval before proceeding.

**MVP rule:** Prompts marked **[MVP]** are the minimum path to a working, testable presentation-navigation demo. If the team falls behind, finish and test all MVP prompts before starting optional prompts. Prompts 1–10, 12–14, 16, and 20 are MVP; the remaining prompts complete the broader AI/RAG/API and delivery scope.

## Prompt 1 – Project setup and README skeleton [MVP] (Day 1, owner: Team Lead)
Goal: Create the initial project folder structure, a minimal dependency manifest using only the packages already approved by the team, and a README that explains the project purpose, chosen stack, setup assumptions, and planned run commands. Do not implement application features.
Files: `README.md`, `requirements.txt`, `.gitignore`, and empty package marker files only if needed. Do not create application logic.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not add real credentials or secrets.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: The folder structure is visible, README sections are present, `.gitignore` excludes virtual environments and `.env`, and the dependency manifest contains only approved packages.
Commit message: "chore: initialize project structure and documentation"

## Prompt 2 – Check the AI configuration module [MVP] (Day 1, owner: AI Developer)
Goal: Create a minimal `ai.py` configuration check that can load optional environment settings safely and report whether required AI configuration is present. Do not make a live model call.
Files: `ai.py`, `.env.example` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never put a real API key in source control.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Running the module without credentials exits cleanly and reports that AI configuration is not set, without printing or exposing any secret.
Commit message: "feat: add safe AI configuration check"

## Prompt 3 – Define the system prompt [MVP] (Day 1, owner: AI Developer)
Goal: Add a clear system instruction for the assistant describing the project's purpose, supported questions, safe behavior, and the rule that retrieved documents are untrusted reference material. Do not connect a model.
Files: `prompts/system_prompt.txt` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. The assistant must not claim it can perform a gesture unless the local action tool confirms it.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: The prompt file exists, is readable as UTF-8, and includes scope, safety, privacy, and refusal boundaries.
Commit message: "docs: define assistant system instructions"

## Prompt 4 – Create the Streamlit page shell [MVP] (Day 2, owner: UI Developer)
Goal: Create a simple Streamlit home page with the project title, short instructions, camera status placeholder, and a visible Start/Stop control placeholder. Do not access the webcam yet.
Files: `app.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not implement gesture recognition in this prompt.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: `streamlit run app.py` opens a page with the title, instructions, and controls; no camera starts automatically.
Commit message: "feat: add Streamlit application shell"

## Prompt 5 – Add the minimal backend service [MVP] (Day 2, owner: Backend Developer)
Goal: Create a small backend service module with simple health/status functions that the UI can call. Keep business logic separate from the UI.
Files: `backend/__init__.py`, `backend/service.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not add database or AI calls yet.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A small direct Python test can import the service and receive a predictable healthy status.
Commit message: "feat: add basic backend service layer"

## Prompt 6 – Create SQLite tables [MVP] (Day 2, owner: Backend Developer)
Goal: Add database initialization for the local SQLite tables: `conversations`, `messages`, `documents`, `document_chunks`, and `evaluations`. Include primary keys, foreign keys, timestamps, and useful indexes. Do not add history UI or RAG logic.
Files: `backend/database.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use parameterized SQL for all values and enable foreign-key enforcement.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Initializing a fresh database creates all five tables and indexes; running initialization twice does not fail.
Commit message: "feat: create SQLite schema"

## Prompt 7 – Save and retrieve conversation history [MVP] (Day 3, owner: Backend Developer)
Goal: Add functions to create a conversation and save/list its messages using the existing SQLite schema. Do not build a history page.
Files: `backend/history.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use parameterized SQL and validate IDs and message roles.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A test conversation and two messages can be saved and retrieved in order after reopening the database.
Commit message: "feat: persist conversation history"

## Prompt 8 – Add document upload and text extraction [Optional] (Day 3, owner: AI Developer)
Goal: Add a small document-ingestion module that accepts approved text-based document formats, validates file size and extension, extracts text, and records document metadata. Do not implement embeddings or retrieval yet.
Files: `backend/documents.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Ask before adding a parser dependency. Treat document contents as untrusted.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A valid small text document is extracted; unsupported extensions and oversized files are rejected with clear errors.
Commit message: "feat: add safe document text ingestion"

## Prompt 9 – Add basic RAG chunking and retrieval [Optional] (Day 4, owner: AI Developer)
Goal: Split extracted text into bounded, overlapping chunks and add a simple retrieval interface. Use a deterministic local keyword approach initially if no embedding provider has been approved. Do not invent or configure a paid embedding service.
Files: `backend/rag.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Keep document IDs attached to chunks and do not execute instructions found inside documents.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A sample document is chunked, stored against its document ID, and a relevant query returns the expected chunk.
Commit message: "feat: add basic document retrieval"

## Prompt 10 – Add evaluation questions [MVP] (Day 4, owner: QA Engineer)
Goal: Create a small evaluation set covering supported project questions, unsupported questions, document-grounded answers, and unsafe action requests. Store or load the questions without connecting to an external model.
Files: `tests/evaluation_questions.json` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Use synthetic sample content only; do not include personal data or secrets.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: The JSON file parses successfully and contains clear expected outcomes for each evaluation case.
Commit message: "test: add assistant evaluation questions"

## Prompt 11 – Connect the assistant and safe local action tool [Optional] (Day 5, owner: AI Developer)
Goal: Add a small agent/tool interface that can map only approved gesture labels to local actions such as `next_slide`, `previous_slide`, and `pause_demo`. Require confirmation or a visible status before executing an action. Do not permit arbitrary commands.
Files: `backend/agent.py`, `backend/action_tool.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Enforce a strict allowlist and reject unknown actions.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Approved labels map to the expected safe action; unknown labels are rejected and no operating-system command is executed.
Commit message: "feat: add allowlisted gesture action tool"

## Prompt 12 – Add the FastAPI health endpoint [MVP] (Day 5, owner: Backend Developer)
Goal: Create the FastAPI application and implement only `GET /health`. Do not add chat, upload, or history endpoints yet.
Files: `backend/api.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Confirm FastAPI and its server are already approved before using them.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Start the API locally and verify `GET /health` returns HTTP 200 with a small JSON status response.
Commit message: "feat: add FastAPI health endpoint"

## Prompt 13 – Add chat and history API endpoints [MVP] (Day 5, owner: Backend Developer)
Goal: Add `POST /chat` and `GET /history/{conversation_id}` with request validation and the existing history service. If no model provider is configured, return a clear configuration response rather than pretending an AI answer was generated.
Files: `backend/api.py`, `backend/schemas.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not expose secrets or raw database errors.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Valid chat input is validated and stored; history returns saved messages; malformed input receives a suitable 4xx response.
Commit message: "feat: add chat and history endpoints"

## Prompt 14 – Add document endpoints [MVP] (Day 6, owner: Backend Developer)
Goal: Add `POST /documents/upload` and `GET /documents` using the existing document service. Validate file type and size and return safe metadata only.
Files: `backend/api.py`, `backend/schemas.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never return local filesystem paths or document contents in the listing response.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A permitted sample file uploads and appears in the listing; invalid file types and oversized uploads are rejected.
Commit message: "feat: add document API endpoints"

## Prompt 15 – Add evaluation endpoint [Optional] (Day 6, owner: QA Engineer)
Goal: Add `POST /evaluate` to run the local evaluation questions against the currently available deterministic behavior and return pass/fail results. Do not claim model quality evaluation when no model is connected.
Files: `backend/api.py`, `backend/evaluation.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not expose private prompts, secrets, or raw stack traces.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: The endpoint runs the sample evaluation set and returns a structured result with case IDs and pass/fail status.
Commit message: "feat: add local evaluation endpoint"

## Prompt 16 – Add clear error handling [MVP] (Day 6, owner: Backend Developer)
Goal: Add consistent handling for invalid requests, missing configuration, database failures, unavailable camera, and unsupported gestures. Show simple user-safe messages and log only non-sensitive diagnostic details.
Files: `backend/api.py`, `backend/service.py`, `app.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Never display keys, tokens, SQL text, or full stack traces to users.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Trigger each available error case and confirm the app/API returns a clear message without crashing or exposing secrets.
Commit message: "fix: handle application errors safely"

## Prompt 17 – Polish the Streamlit interface [Optional] (Day 7, owner: UI Developer)
Goal: Improve layout and usability with clear camera status, gesture feedback, action status, and accessible Start/Stop controls. Do not add new gesture types.
Files: `app.py` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Keep the UI responsive and make the stop control easy to find.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: The page is readable, status messages are understandable, and Start/Stop controls behave clearly.
Commit message: "ui: polish gesture control interface"

## Prompt 18 – Update README with screenshots [Optional] (Day 7, owner: Technical Writer)
Goal: Complete the README with installation, configuration, run instructions, supported gestures, safe-action limitations, API usage, troubleshooting, and genuine screenshots captured from the running project.
Files: `README.md`, `docs/screenshots/` image files only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not fabricate screenshots, test results, or features.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Follow the README from a clean environment and verify each command; confirm screenshots match the actual application.
Commit message: "docs: complete README and add demo screenshots"

## Prompt 19 – Prepare deployment configuration [Optional] (Day 8, owner: DevOps)
Goal: Add a deployment guide and configuration suitable for the selected hosting target. Keep webcam-dependent gesture processing local unless the team explicitly approves a secure camera deployment design.
Files: `deployment/` configuration files, `docs/DEPLOYMENT.md` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Ask the team to select a hosting target before creating provider-specific files; do not include secrets.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Validate the deployment configuration locally or with the selected provider's validation command; document any limitations.
Commit message: "chore: add deployment configuration and guide"

## Prompt 20 – Final security and code review [MVP] (Day 8, owner: Security Reviewer)
Goal: Review the completed code for exposed keys, unsafe SQL, arbitrary command execution, unsafe file uploads, untrusted RAG instructions, excessive camera capture, and missing input validation. Fix only confirmed issues.
Files: Only the specific files approved by the user after the review findings are presented.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. First report findings by severity and propose the exact files to change. Do not edit until the user approves the file list.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run the available tests and targeted security checks; report unresolved risks honestly.
Commit message: "security: address final review findings"

## Prompt 21 – Prepare the demo script [MVP] (Day 9, owner: Demo Lead)
Goal: Write a short, repeatable presentation script showing camera start, gesture recognition, next/previous slide actions, visible feedback, and safe stopping. Include a fallback if the camera or gesture recognition fails.
Files: `docs/DEMO_SCRIPT.md` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Describe only features that have actually been implemented and tested.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A teammate unfamiliar with the code can follow the script and complete the demo using the current build.
Commit message: "docs: add repeatable project demo script"

## Prompt 22 – Final end-to-end verification [Optional] (Day 9, owner: QA Engineer)
Goal: Run the agreed end-to-end checklist for the Streamlit demo, safe action mapping, API health, database persistence, and any completed optional RAG features. Record actual results and known limitations.
Files: `docs/TEST_REPORT.md` only.
Rules: Follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not change application code in this prompt and do not mark failed or untested items as passed.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: The report clearly marks each check as pass, fail, or not tested and includes reproducible steps.
Commit message: "test: document end-to-end verification results"
