import json
from pathlib import Path

from . import style


class Catalog:
    def __init__(self, root):
        root = Path(root)
        topics = [json.loads(p.read_text(encoding="utf-8-sig")) for p in (root/"topics").glob("*.json")]
        self.topics = {t["id"]:t for t in sorted(topics,key=lambda t:t["order"])}
        self.problems = {}
        for path in (root/"problems").glob("*/problem.json"):
            p = json.loads(path.read_text(encoding="utf-8-sig"))
            for key in ("starter","solution"):
                p[key] = (path.parent / f"{key}.py").read_text(encoding="utf-8-sig")
            form = (p["tests"],p.get("kinds"),("tree" if p["topic"] == "trees" else "list") if p.get("nodes_out") else None)
            p["starter"] = style.solution(p["starter"],*form)[0]
            p["solution"], p["params"] = style.solution(p["solution"],*form)
            self.problems[p["id"]] = p
        self.problems = dict(sorted(self.problems.items(),key=lambda item:item[1]["order"]))

