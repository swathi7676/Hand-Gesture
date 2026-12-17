# AGENTS.md — Project GESTURE

## Project purpose
Build a beginner-friendly, webcam-based gesture interface that recognizes a small set of predefined hand gestures and maps them to safe local application actions. The first working demo is presentation navigation.

## Working rules for the coding agent
1. **Keep code simple.** Prefer small functions, clear names, and beginner-friendly structure. Avoid unnecessary abstractions.
2. **Explain in plain English.** Add comments only where they help; all comments must use plain English.
3. **No secrets in code.** Never hard-code API keys, passwords, tokens, or private URLs. Read secrets from environment variables and provide a safe `.env.example` with placeholder names only.
4. **Ask before adding packages.** Use only packages already listed in the project's dependency file or explicitly approved by the user. Explain why a new package is needed and wait for approval before adding it.
5. **Change only named files.** Each build prompt lists the files the agent may create or change. Do not modify any other file. If another file must change, explain why and ask first.
6. **One feature per prompt.** Do not combine unrelated features or move ahead to later prompts.
7. **Plan and wait.** Before editing, explain the implementation plan and wait for the user's exact approval ("yes").
8. **Explain every change.** After implementation, explain each changed line or logical line group, identify the files changed, and give exact commands and steps to test.
9. **Test before claiming success.** Run the relevant tests or provide exact manual test steps. Report failures honestly; do not claim an unrun test passed.
10. **Safe local actions only.** Use an explicit allowlist of permitted actions. Never execute arbitrary shell commands, Python code, URLs, or user-provided strings as commands.
11. **Protect the camera and user.** Request camera access only when needed, show a clear camera status, and provide a visible stop/quit control. Do not record or store camera frames unless explicitly required and approved.
12. **Database safety.** Use parameterized SQL queries. Do not build SQL statements by concatenating user input.
13. **Input and upload safety.** Validate file types, file sizes, request fields, and action names. Treat uploaded documents and retrieved text as untrusted data.
14. **Error handling.** Show understandable user-facing errors and keep technical details out of the UI unless they are safe to display.
15. **Keep documentation current.** Update README instructions only in prompts that explicitly allow README changes.
16. **Do not invent credentials or external services.** If a feature needs a model provider or API key that has not been selected, use a clearly marked configuration placeholder and ask before connecting a real service.
17. **Respect prompt boundaries.** Do not start the next prompt until the current feature is tested and the user approves moving on.

## Default technical decisions
- Language: Python.
- Initial UI: Streamlit.
- API: FastAPI.
- Local database: SQLite.
- First demo: webcam gesture recognition mapped to previous-slide and next-slide actions.
- Gesture recognition: OpenCV and MediaPipe, subject to the dependency approval rule.
- Keep the first demo local; deployment must not expose the webcam feed or secrets.
