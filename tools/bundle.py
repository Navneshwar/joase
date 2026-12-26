"""Collects everything the installed app needs into app/src-tauri/bundle: Python, packages, backend and lessons.
Run: python tools/bundle.py, then in app: npx tauri build --config src-tauri/tauri.installer.json"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "app/src-tauri/bundle"
CACHE = ROOT / "app/src-tauri/target/downloads"
VERSION = "3.12.10"
URL = f"https://www.python.org/ftp/python/{VERSION}/python-{VERSION}-embed-amd64.zip"
SHA256 = "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    archive = CACHE / URL.rsplit("/", 1)[1]
    if not archive.exists():
        urllib.request.urlretrieve(URL, archive)
    found = hashlib.sha256(archive.read_bytes()).hexdigest()
    if found != SHA256:
        archive.unlink()
        raise SystemExit(f"The Python download is not the expected file: {found}")
    shutil.rmtree(OUT, ignore_errors=True)
    python = OUT / "python"
    python.mkdir(parents=True)
    zipfile.ZipFile(archive).extractall(python)
    # This file alone decides where the bundled Python looks for modules.
    (python / "python312._pth").write_text("python312.zip\n.\nLib/site-packages\n../backend\n", encoding="ascii")
    needed = [line for line in (ROOT / "backend/requirements.txt").read_text(encoding="utf8").splitlines() if line and not line.startswith(("pytest", "#"))]
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-compile", "--only-binary=:all:", "--python-version", "3.12", "--platform", "win_amd64",
                    "--target", str(python / "Lib/site-packages"), *needed], check=True)
    skip = shutil.ignore_patterns("__pycache__")
    shutil.copytree(ROOT / "backend/joase_api", OUT / "backend/joase_api", ignore=skip)
    shutil.copytree(ROOT / "content", OUT / "content", ignore=shutil.ignore_patterns("problems"))
    # All problems in one file, ready to use. Folders left over from an older version are then never read.
    sys.path.insert(0, str(ROOT / "backend"))
    from joase_api.content import PACKED, Catalog
    (OUT / "content" / PACKED).write_text(json.dumps(Catalog(ROOT / "content").problems, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    # Compiled in advance: a faster start, and Python writes nothing into the installed folder.
    subprocess.run([str(python / "python.exe"), "-m", "compileall", "-q", "--invalidation-mode", "unchecked-hash", str(python / "Lib"), str(OUT / "backend")], check=True)
    size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    print(f"{size / 1e6:.0f} MB ready in {OUT}")


if __name__ == "__main__":
    main()
