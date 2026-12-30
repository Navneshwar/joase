# JOASE

An app for practising coding interviews in Python and SQL, with a knight who remembers your mistakes. It runs on Windows, on Android and in your browser, and everything stays on your device.

JOASE is an individual project by [Navneshwar](https://github.com/Navneshwar).

[![Download for Windows](https://img.shields.io/badge/Download-Windows-0078D4?style=for-the-badge)](https://github.com/Navneshwar/joase/releases/download/v0.7.1/JOASE_0.7.1_x64-setup.exe)
[![Download for Android](https://img.shields.io/badge/Download-Android-34A853?style=for-the-badge)](https://github.com/Navneshwar/joase/releases/download/v0.7.1/JOASE-0.7.1.apk)

**Website:** https://navneshwar.github.io/joase/

**Try it in your browser:** https://navneshwar.github.io/joase/app/ (everything except the AI)

[![Total downloads](https://img.shields.io/github/downloads/Navneshwar/joase/total?label=downloads)](https://github.com/Navneshwar/joase/releases)

![The roadmap of JOASE on a PC: a mountain with one camp per topic](docs/pictures/pc.webp)

![Roadmap, question, code and replay on a phone](docs/pictures/phone.webp)

- **Questions**: 1,033 interview questions (885 Python, 148 SQL), each in a story of our own, plus 45 classics adapted from CSES. If time is short, start with the lists First 75, Core 150 or SQL 50.
- **Learn**: 81 method pages with moving pictures, and a quiz: which method fits?
- **Replay**: watch your own code or query work, step by step.
- **Today**: a short plan for the day from your interview date, your study list, the reviews and flashcards.
- **After solving**: another way to solve it (673 questions), similar questions, and a race against the model solution.
- **Scratchpad**: run any Python or SQL from class, watch it step by step, and let the AI explain it.
- **Tests**: papers of one easy, one medium and one hard question, with a clock and no hints. Together they hold every interview question. A free interview is there too.
- **Challenge a friend**: a short code gives a friend the same test, and JOASE says who won. No internet, no accounts.
- **The mistake hydra**: a monster with five heads, made of your most frequent mistake. Solving cuts them off.
- **Rescue plan**: a timetable for exactly the hours before your interview.
- **Core subjects**: 136 theory questions about data structures, databases, OOP, operating systems, networks and more, to read or as flashcards.
- **Pro tools**: 33 lessons on what professionals write, such as `lambda`, `Counter` and window functions, each with a checked rewrite. JOASE also finds places for them in your own code.
- **Train**: break buggy code, rebuild a solution from loose lines, be the computer, guess the cost. After solving, race the model solution.
- **Your data**: a printable notebook of what you solved, and a copy that can be loaded again.
- **My report**: your level, what the next one needs, and what to improve first.
- **Hang out**: talk with the knight for fun, with a roast meter made of your real numbers.
- **My problems**: paste a question (functions, whole classes, or SQL), or type quick notes in class and let the AI write the question.
- **Updates**: a button in Settings gets the newest version. JOASE never looks for one by itself. [What is new](https://navneshwar.github.io/joase/#new)
- **Help**: 62 pages, and a question box answered by the AI on your device.

## Install it on a phone
Download `JOASE-0.7.1.apk` from the [releases](../../releases) on the phone, tap it, and allow the installation when Android asks. It needs Android 10 or newer on a 64-bit ARM phone. The app brings Python and all lessons. At the first start it offers to download the AI (1.1 GB, Qwen2.5-Coder 1.5B), and works without it too.

## Install it on a PC
Run `JOASE_0.7.1_x64-setup.exe` from the [releases](../../releases). It needs no administrator rights and no internet, and brings its own Python and all lessons. The installer is not signed, so Windows may warn you: choose “More info”, then “Run anyway”. A PC without WebView2 (Windows 11 has it) fetches that once.

Your progress is kept apart in `%APPDATA%\app.joase.desktop`, so a newer version keeps it. From 0.7.0 on, the button under Settings installs it for you.

The AI is optional: Ollama with `qwen2.5-coder:3b` and `embeddinggemma`, and `qwen3:4b` for Hang out. JOASE finds it beside the folder in the `OLLAMA_MODELS` setting, starts it, and stops it again.

## Build the phone app and the web version
```powershell
backend\.venv\Scripts\python tools\mobile.py --apk
```
Without `--apk` it builds only the web version, and downloads what that needs. GitHub does this for the website. Downloads, tools and results are in `E:\joase-mobile` (or in the folder named by `JOASE_MOBILE`). The app is signed with `mobile/joase-release.keystore`. Keep a copy of that file and its password file: without them no newer version can replace the installed app. The folder `web` there is the same app as a website. It needs https, or localhost.

How it works: `backend/joase_api/phone.py` runs the same backend on Python in WebAssembly, `app/src/phone` holds the bar, the code keys and the two workers, and `mobile/android` is a window around it that also runs llama.cpp.

## Build the installer
```powershell
backend\.venv\Scripts\python tools\bundle.py --installer
```
The result is in `app/src-tauri/target/release/bundle/nsis`. If Tauri's own download of NSIS times out, download its two files by hand and point `TAURI_BUNDLER_TOOLS_GITHUB_MIRROR_TEMPLATE` at a local copy. Tauri still checks their fingerprints.

## Publish a version
1. Raise the version in `app/src-tauri/tauri.conf.json` and `Cargo.toml`, and write what is new at the top of `app/site/versions.json`. The website shows this list.
2. Build the phone app and the installer, then run `python tools/release.py`. It writes `app/site/public/latest.json`, the file the update button asks.
3. Create the GitHub release `v<version>` with both files, then push. In this order, the button never finds a version whose files are missing.

Updates for Windows are signed with `app/src-tauri/joase-update.key`. Keep a copy of it and its password file: without them no installed JOASE accepts an update.

## Develop
```powershell
cd app; npx tauri dev                                              # window with live reload
cd backend; .venv\Scripts\python -m pytest -q                      # backend tests
cd backend; .venv\Scripts\python -m joase_api.check_content         # every solution passes, every wrong one fails
cd app; npm test                                                   # the real app in a browser, needs: npx playwright install chromium
```
GitHub runs these checks after every push. To add questions, read the start of `backend/tools/build_pack.py`. These tools check them:
```powershell
cd backend
.venv\Scripts\python tools\build_pack.py          # builds new problems, each answer worked out by two solutions
.venv\Scripts\python tools\lists.py               # picks the three study lists again
.venv\Scripts\python tools\mutate.py report.json  # small mistakes in each solution: do the tests notice?
.venv\Scripts\python tools\another.py candidates.json # picks and checks second solutions
.venv\Scripts\python tools\sharpen.py report.json # adds tests for those that slipped through
.venv\Scripts\python tools\ai_try.py results.json # the local AI solves every question from its text alone
```

## Safety
- Code you run on a PC has a time and memory limit, but it is not a sandbox: it can reach the same files you can. On a phone and in a browser it has no files, no storage and no internet.
- The AI only ever returns text. The one piece of its code that runs unread, the quick solution for notes, may only compute (`backend/joase_api/guard.py`).
- JOASE goes online for an update only while you press the button. Windows updates must carry our signature, and Android checks the signature of the app itself.
- The phone's page can load nothing from the internet. The model file is checked against a fixed fingerprint, and the model answers only with a key that is new at every start.

## Licence
The code is under the [MIT licence](LICENSE). The 68 problems adapted from the CSES Problem Set (the 45 classics and 23 of the interview questions) stay under CC BY-NC-SA 4.0, so they may not be sold: see [content/LICENSES.md](content/LICENSES.md).

The apps bring other people's work with them: Python (PSF), FastAPI and llama.cpp (MIT), Pyodide (MPL 2.0) and the Gabarito font (OFL). The AI model for Android, Qwen2.5-Coder 1.5B (Apache 2.0), is downloaded from Hugging Face. The licences of all parts are in [app/licenses.txt](app/licenses.txt) and in the app under Settings. `tools/notices.py` collects them.

The AI models for the PC are not part of JOASE and have their own terms. Qwen2.5-Coder 3B may only be used for non-commercial purposes ([licence](https://huggingface.co/Qwen/Qwen2.5-Coder-3B-Instruct/blob/main/LICENSE)).

JOASE is not connected with CSES, with any other practice website or with any company. How to ask for a change or a removal: [NOTICE.md](NOTICE.md). JOASE collects no personal data: [PRIVACY.md](PRIVACY.md).
