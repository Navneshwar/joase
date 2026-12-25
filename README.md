# JOASE

A desktop app for learning data structures and algorithms in Python, with a knight who remembers your mistakes. Everything stays on this PC.

## Open it
Double-click `app/src-tauri/target/debug/joase.exe`. Until the installer exists, keep this folder where it is: the program uses the Python and lessons inside it.

Rebuild it after changing the code: `cd app; npx tauri build --debug --no-bundle`

## Develop
```powershell
cd app; npx tauri dev                                              # window with live reload
cd backend; .venv\Scripts\python -m pytest -q                      # backend tests
cd backend; .venv\Scripts\python -m joase_api.check_content         # every solution passes, every wrong one fails
```
The design is in `docs/superpowers/specs`, the plan and API in `docs/superpowers/plans`.

Code you run in JOASE has a time and memory limit, but it is not a sandbox: it can reach the same files you can.
