"""Builds JOASE for phones and browsers. Everything big stays outside the project, in E:/joase-mobile (change it with JOASE_MOBILE).
Run: backend/.venv/Scripts/python tools/mobile.py          the web version, in E:/joase-mobile/web
     backend/.venv/Scripts/python tools/mobile.py --apk    also the Android app"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("JOASE_MOBILE", "E:/joase-mobile"))
PYODIDE = HOME / "downloads/py/node_modules/pyodide"
WHEELS = HOME / "downloads/py"
WEB = HOME / "web"


def run(*command, **kw):
    subprocess.run([str(c) for c in command], check=True, **kw)


def engine():
    stage = HOME / "stage"
    shutil.rmtree(stage, ignore_errors=True)
    shutil.copytree(ROOT / "backend/joase_api", stage / "backend/joase_api", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "content", stage / "content", ignore=shutil.ignore_patterns("problems"))
    sys.path.insert(0, str(ROOT / "backend"))
    from joase_api.content import PACKED, Catalog
    (stage / "content" / PACKED).write_text(json.dumps(Catalog(ROOT / "content").problems, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    run("node", ROOT / "mobile/engine.mjs", PYODIDE, WHEELS, stage, HOME)


def web():
    app = ROOT / "app"
    run(shutil.which("npx"), "tsc", "-b", cwd=app)
    run(shutil.which("npx"), "vite", "build", "--mode", "phone", "--base", "./", "--outDir", WEB, "--emptyOutDir", cwd=app)
    (WEB / "py").mkdir()
    for name in ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"):
        shutil.copy(PYODIDE / name, WEB / "py" / name)
    for name in ("engine.zip", "content.zip"):
        shutil.copy(HOME / name, WEB / "py" / name)
    for path in (app / "phone").glob("*"):
        shutil.copy(path, WEB / path.name)
    files = sorted(p.relative_to(WEB).as_posix() for p in WEB.rglob("*") if p.is_file() and p.name != "sw.js")
    total = hashlib.sha256()
    for name in files:
        total.update(name.encode() + (WEB / name).read_bytes())
    worker = WEB / "sw.js"
    text = worker.read_text(encoding="utf8").replace("__VERSION__", total.hexdigest()[:12])
    worker.write_text(text.replace("/*FILES*/", json.dumps(["./", *files])[1:-1]), encoding="utf8")
    print(f"{sum(p.stat().st_size for p in WEB.rglob('*') if p.is_file()) / 1e6:.0f} MB ready in {WEB}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", action="store_true")
    parser.add_argument("--quick", action="store_true", help="keep the engine of the last build")
    args = parser.parse_args()
    if not (args.quick and (HOME / "content.zip").exists()):
        engine()
    web()
    if args.apk:
        run(sys.executable, ROOT / "mobile/apk.py")
