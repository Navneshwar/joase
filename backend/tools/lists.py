"""Picks the study lists by our own rule: go round the methods in the order of the roadmap and take the easiest question left in each.
Run in backend: python tools/lists.py"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2] / "content"
sys.path.insert(0, str(ROOT.parent / "backend"))
from joase_api.content import Catalog

catalog, out = Catalog(ROOT), []
topics = list(catalog.topics)
for name, title, track, size in (("first-75", "First 75", "python", 75), ("core-150", "Core 150", "python", 150), ("sql-50", "SQL 50", "sql", 50)):
    shelves = {}
    for p in catalog.problems.values():  # from easy to hard
        if p["asked"] and p["topic"] in topics and catalog.topics[p["topic"]].get("track", "python") == track:
            shelves.setdefault((topics.index(p["topic"]), p["method"]), []).append(p["id"])
    picked = []
    while len(picked) < size:
        picked += [shelves[key].pop(0) for key in sorted(shelves) if shelves[key]]
    out.append(f' {{"id": "{name}", "title": "{title}", "track": "{track}", "questions": {json.dumps(picked[:size])}}}')
(ROOT / "lists.json").write_text("[\n" + ",\n".join(out) + "\n]\n", encoding="utf8", newline="\n")
