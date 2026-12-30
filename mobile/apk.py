"""Builds and signs the Android app from E:/joase-mobile/web. No Gradle: the app is three Java files. Started by tools/mobile.py --apk."""
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
HOME = Path(os.environ.get("JOASE_MOBILE", "E:/joase-mobile"))
JDK = Path(os.environ.get("JAVA_HOME") or max(Path("C:/Program Files/Java").glob("jdk-*")))
TOOLS = next((HOME / "sdk/build-tools").glob("*"))
ANDROID = HOME / "sdk/platform/android-36/android.jar"
LLAMA = next((HOME / "downloads/llama").glob("llama-b*"))
# Without this key no later version can replace the installed app, so it lives beside the sources and belongs into every backup.
KEYS = HERE / "joase-release.keystore"
SECRET = HERE / "joase-release.password"
DEBUG = "--test" in sys.argv  # a build whose page can be inspected, only for tests


def run(*command, **kw):
    subprocess.run([str(c) for c in command], check=True, **kw)


def blank(data):
    """llama.cpp carries a web page of 2.7 MB. JOASE switches it off, so its packed files become zeros, which take no room."""
    at = 0
    while (at := data.find(b"\x1f\x8b\x08", at)) >= 0:
        unpack = zlib.decompressobj(31)
        try:
            unpack.decompress(bytes(data[at:]))
        except zlib.error:
            unpack = None
        if unpack and unpack.eof:  # a whole gzip file, its checksum included
            size = len(data) - at - len(unpack.unused_data)
            data[at:at + size] = bytes(size)
            at += size
        else:
            at += 1


def lean(source, target):
    """Drops the debug data at the end of a library, nine tenths of it. The section table stays, because Android reads it."""
    data = bytearray(source.read_bytes())
    blank(data)
    table, count, names = struct.unpack_from("<Q", data, 40)[0], *struct.unpack_from("<HH", data, 60)
    rows = [list(struct.unpack_from("<IIQQQQIIQQ", data, table + 64 * i)) for i in range(count)]
    title = bytes(data[rows[names][4]:rows[names][4] + rows[names][5]])
    programs, size = struct.unpack_from("<Q", data, 32)[0], struct.unpack_from("<H", data, 56)[0]
    end = max([programs + 56 * size] + [sum(struct.unpack_from("<QQQQ", data, programs + 56 * i + 8)[::3]) for i in range(size)])
    out = data[:end]
    for i, row in enumerate(rows):
        if i == names:
            row[4] = len(out)
        elif not row[2] & 2:  # not loaded into memory
            rows[i] = [0] * 10
    out += title
    out += bytes(-len(out) % 8)
    struct.pack_into("<Q", out, 40, len(out))
    for row in rows:
        out += struct.pack("<IIQQQQIIQQ", *row)
    target.write_bytes(out)


def main():
    work = HOME / "apk"
    shutil.rmtree(work, ignore_errors=True)
    (work / "classes").mkdir(parents=True)
    libs = work / "lib/arm64-v8a"
    libs.mkdir(parents=True)
    for name in ["llama-server", "libllama-server-impl.so", "libllama-common.so", "libmtmd.so", "libllama.so", "libggml.so", "libggml-base.so", *[p.name for p in LLAMA.glob("libggml-cpu-*.so")]]:
        lean(LLAMA / name, libs / (name if name.endswith(".so") else f"lib{name}.so"))
    # The program finds its libraries beside itself. Not every phone listens to LD_LIBRARY_PATH.
    sys.path.insert(0, str(HOME / "sdk/lief"))
    import lief
    program = lief.parse(str(libs / "libllama-server.so"))
    program.add(lief.ELF.DynamicEntryRunPath("$ORIGIN"))
    program.write(str(libs / "libllama-server.so"))
    res = work / "res"
    shutil.copytree(HERE / "android/res", res)
    (res / "mipmap-xxxhdpi").mkdir()
    shutil.copy(ROOT / "app/src-tauri/icons/icon.png", res / "mipmap-xxxhdpi/icon.png")
    version = json.loads((ROOT / "app/src-tauri/tauri.conf.json").read_text(encoding="utf8"))["version"]
    major, minor, patch = map(int, version.split("."))
    run(TOOLS / "aapt2.exe", "compile", "--dir", res, "-o", work / "res.zip")
    run(TOOLS / "aapt2.exe", "link", "-o", work / "base.apk", "-I", ANDROID, "--manifest", HERE / "android/AndroidManifest.xml", "--min-sdk-version", "29", "--target-sdk-version", "34",
        "--version-code", major * 10000 + minor * 100 + patch, "--version-name", version, *(["--debug-mode"] if DEBUG else []), work / "res.zip")
    run(JDK / "bin/javac.exe", "-nowarn", "--release", "11", "-cp", ANDROID, "-d", work / "classes", *(HERE / "android/src").rglob("*.java"))
    run(JDK / "bin/java.exe", "-cp", TOOLS / "lib/d8.jar", "com.android.tools.r8.D8", "--release", "--min-api", "29", "--lib", ANDROID, "--output", work, *(work / "classes").rglob("*.class"))
    with zipfile.ZipFile(work / "base.apk", "a", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(work / "classes.dex", "classes.dex")
        for path in sorted(libs.glob("*.so")):
            z.write(path, f"lib/arm64-v8a/{path.name}")
        for path in sorted((HOME / "web").rglob("*")):
            name = "assets/web/" + path.relative_to(HOME / "web").as_posix()
            if path.name == "sw.js":
                # The files are already in the app, so no second copy of them.
                z.writestr(name, re.sub(r"FILES = \[.*?\]", "FILES = []", path.read_text(encoding="utf8"), count=1, flags=re.S))
            elif path.is_file():
                z.write(path, name, zipfile.ZIP_STORED if path.suffix in (".zip", ".woff2") else zipfile.ZIP_DEFLATED)
    if not KEYS.exists():
        SECRET.write_text(os.urandom(24).hex(), encoding="ascii")
        run(JDK / "bin/keytool.exe", "-genkeypair", "-keystore", KEYS, "-storepass:file", SECRET, "-alias", "joase", "-keyalg", "RSA", "-keysize", "3072", "-validity", "20000", "-dname", "CN=JOASE")
    target = HOME / f"JOASE-{'test' if DEBUG else version}.apk"
    run(TOOLS / "zipalign.exe", "-f", "-p", "4", work / "base.apk", work / "aligned.apk")
    run(JDK / "bin/java.exe", "-jar", TOOLS / "lib/apksigner.jar", "sign", "--ks", KEYS, "--ks-pass", f"file:{SECRET}", "--v4-signing-enabled", "false", "--out", target, work / "aligned.apk")
    print(f"{target.stat().st_size / 1e6:.0f} MB: {target}")


if __name__ == "__main__":
    main()
