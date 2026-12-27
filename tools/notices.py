"""Collects the licences of everything the apps and the website bring along into app/licenses.txt.
Run it again when a dependency changes, after tools/bundle.py: python tools/notices.py"""
import json
import pathlib
import subprocess
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = ROOT / "app"
PYTHON = APP / "src-tauri/bundle/python"
NAMES = ("license", "licence", "copying", "notice", "unlicense")
RAW = "https://raw.githubusercontent.com/"
# What only the phone and web versions bring. These are no packages that a tool could list.
FETCHED = [("llama.cpp (Android app)", "https://github.com/ggml-org/llama.cpp", "ggml-org/llama.cpp/master/LICENSE"),
           ("JSON for Modern C++, in llama.cpp (Android app)", "https://github.com/nlohmann/json", "nlohmann/json/develop/LICENSE.MIT"),
           ("cpp-httplib, in llama.cpp (Android app)", "https://github.com/yhirose/cpp-httplib", "yhirose/cpp-httplib/master/LICENSE"),
           ("Pyodide (Android app and web version)", "https://github.com/pyodide/pyodide", "pyodide/pyodide/main/LICENSE")]


def texts(folder):
    """The licence files of one package. With a choice of licences, the MIT one is enough."""
    found = sorted(f for f in folder.rglob("*") if f.is_file() and f.name.lower().startswith(NAMES) and f.suffix.lower() not in (".py", ".pyc", ".rs", ".js"))
    mit = [f for f in found if "mit" in f.name.lower()]
    return [f.read_text(encoding="utf8", errors="replace").strip() for f in mit or found]


def javascript():
    for place, p in json.loads((APP / "package-lock.json").read_text(encoding="utf8"))["packages"].items():
        if place and not p.get("dev"):
            name = place.split("node_modules/")[-1]
            yield f"{name} {p['version']}", p.get("license"), f"https://www.npmjs.com/package/{name}", texts(APP / place)


def rust():
    data = json.loads(subprocess.run(["cargo", "metadata", "--format-version", "1", "--filter-platform", "x86_64-pc-windows-msvc"], cwd=APP / "src-tauri", check=True, capture_output=True).stdout)
    packages, nodes = ({x["id"]: x for x in rows} for rows in (data["packages"], data["resolve"]["nodes"]))
    todo, seen = [data["resolve"]["root"]], set()
    while todo:
        at = todo.pop()
        if at in seen:
            continue
        seen.add(at)
        # Tools that only help to build are not in the program.
        todo += [d["pkg"] for d in nodes[at]["deps"] if any(k["kind"] is None for k in d["dep_kinds"]) and not any("proc-macro" in t["kind"] for t in packages[d["pkg"]]["targets"])]
    for p in sorted((packages[i] for i in seen - {data["resolve"]["root"]}), key=lambda p: (p["name"], p["version"])):
        yield f"{p['name']} {p['version']}", p["license"], p["repository"], texts(pathlib.Path(p["manifest_path"]).parent)


def python():
    yield "Python", "PSF-2.0", "https://www.python.org", [(PYTHON / "LICENSE.txt").read_text(encoding="utf8", errors="replace").strip()]
    for folder in sorted((PYTHON / "Lib/site-packages").glob("*.dist-info")):
        yield folder.name.removesuffix(".dist-info").replace("-", " "), None, f"https://pypi.org/project/{folder.name.split('-')[0]}", texts(folder)


def fetched():
    for name, home, path in FETCHED:
        with urllib.request.urlopen(RAW + path, timeout=30) as r:
            yield name, None, home, [r.read().decode().strip()]


def main():
    known, out = {}, ["JOASE brings the work of many other people. Thank you. These are their licences.",
                      "The source code of each part is at its address. The parts under the Mozilla Public License 2.0 are used unchanged."]
    count = 0
    for part in (javascript, python, fetched, rust):
        for name, kind, home, found in part():
            count += 1
            head = f"{'=' * 70}\n{name}\n{home or ''}" + (f"\nLicence: {kind}" if kind else "")
            assert found or kind, f"{name} names no licence"
            body = []
            for text in found:
                key = " ".join(text.split())
                body.append(f"The same text as for {known[key]}." if key in known else text)
                known.setdefault(key, name)
            out.append("\n\n".join([head, *body]))
    (APP / "licenses.txt").write_text("\n\n".join(out) + "\n", encoding="utf8", newline="\n")
    print(f"{count} parts, {(APP / 'licenses.txt').stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
