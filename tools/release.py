"""Prepares the publishing of the version in tauri.conf.json, after both builds: checks that the website lists its changes, points the README at the
new files, and writes latest.json, the file the update button asks. Run: python tools/release.py
Then: create the GitHub release with both files, and push only after that. The push puts the website online."""
import hashlib
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
APK_HOME = Path(os.environ.get("JOASE_MOBILE", "E:/joase-mobile"))


def main():
    version = json.loads((ROOT / "app/src-tauri/tauri.conf.json").read_text(encoding="utf8"))["version"]
    newest = json.loads((ROOT / "app/site/versions.json").read_text(encoding="utf8"))[0]
    if newest["version"] != version or not newest["changes"]:
        raise SystemExit(f"Write down what is new in {version} first, at the top of app/site/versions.json.")
    setup = ROOT / f"app/src-tauri/target/release/bundle/nsis/JOASE_{version}_x64-setup.exe"
    apk = APK_HOME / f"JOASE-{version}.apk"
    signature = setup.with_name(setup.name + ".sig")
    for file in (setup, signature, apk):
        if not file.exists():
            raise SystemExit(f"Build this first: {file}")
    if signature.stat().st_mtime < setup.stat().st_mtime - 60:
        raise SystemExit("The signature is older than the installer. Build the installer again.")
    files = f"https://github.com/Navneshwar/joase/releases/download/v{version}/"
    data = apk.read_bytes()
    latest = dict(version=version, notes="\n".join(newest["changes"]),
                  platforms={"windows-x86_64": dict(url=files + setup.name, signature=signature.read_text(encoding="ascii").strip())},
                  android=dict(url=files + apk.name, sha256=hashlib.sha256(data).hexdigest(), size=len(data)))
    (ROOT / "app/site/public/latest.json").write_text(json.dumps(latest, indent=1, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf8")
    text = re.sub(r"/download/v[\d.]+/", f"/download/v{version}/", text)
    text = re.sub(r"JOASE_[\d.]+_x64", f"JOASE_{version}_x64", re.sub(r"JOASE-[\d.]+\.apk", f"JOASE-{version}.apk", text))
    readme.write_text(text, encoding="utf8", newline="\n")
    print(f"Ready to publish {version}: {setup} and {apk}")


if __name__ == "__main__":
    main()
