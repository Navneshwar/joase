import json
from pathlib import Path

from . import style


def save(path, data):
    """One line per field and per test, so that files stay small and changes stay readable."""
    def flat(v):
        return json.dumps(v,ensure_ascii=False)
    lines = [f' {flat(k)}: ' + ("[\n  " + ",\n  ".join(map(flat,v)) + "\n ]" if k in ("tests","examples","hints") and v else flat(v)) for k,v in data.items()]
    path.write_text("{\n" + ",\n".join(lines) + "\n}\n",encoding="utf8",newline="\n")


def styled(p, code):
    """One of our plain functions in the class form that the learner sees."""
    nodes = ("tree" if p["topic"] == "trees" else "list") if p.get("nodes_out") else None
    return style.solution(code,p["tests"],p.get("kinds"),nodes,p["compare"] == "mutated_first_arg")


# The installed app reads all problems from this one file: opening thousands of small ones takes Windows ten seconds.
PACKED = "problems.json"
LEVELS = ["easy","medium","hard"]


class Catalog:
    def __init__(self, root):
        root = self.root = Path(root)
        topics = [json.loads(p.read_text(encoding="utf-8-sig")) for p in (root/"topics").glob("*.json")]
        self.topics = {t["id"]:t for t in sorted(topics,key=lambda t:t["order"])}
        lists = root/"lists.json"
        self.lists = json.loads(lists.read_text(encoding="utf8")) if lists.exists() else []
        theory = root/"theory.json"
        self.theory = json.loads(theory.read_text(encoding="utf8")) if theory.exists() else []
        another = root/"another.json"
        self.another = json.loads(another.read_text(encoding="utf8")) if another.exists() else {}
        papers = root/"papers.json"
        self.papers = json.loads(papers.read_text(encoding="utf8")) if papers.exists() else {}
        packed = root/PACKED
        if packed.exists():
            self.problems = json.loads(packed.read_text(encoding="utf8"))
            return
        names = root/"questions.json"
        names = json.loads(names.read_text(encoding="utf8")) if names.exists() else {}
        links = root/"networks.json"
        links = json.loads(links.read_text(encoding="utf8")) if links.exists() else {}
        on_list = {}
        for plan in self.lists:
            for slug in plan["questions"]:
                on_list.setdefault(slug,[]).append(plan["id"])
        self.problems = {}
        for path in (root/"problems").glob("*/problem.json"):
            p = json.loads(path.read_text(encoding="utf-8-sig"))
            # Learners look for a question by the name it has in interviews. Our own title stays as the scene.
            slug = p.get("also") or ((p.get("link") or {}).get("url") or "").rstrip("/").split("/")[-1]
            known = names.get(slug)
            p["lists"] = on_list.get(slug,[])
            p["network"] = links.get(p["id"])
            p["asked"] = known["site"] if known else None
            if known:
                p["scene"], p["title"] = p["title"], known["name"]
                p["difficulty"] = known.get("level",p["difficulty"])
            if p.get("tables"):
                for key in ("starter","solution"):
                    p[key] = (path.parent / f"{key}.sql").read_text(encoding="utf-8-sig")
                p["params"] = []
                self.problems[p["id"]] = p
                continue
            for key in ("starter","solution"):
                p[key] = (path.parent / f"{key}.py").read_text(encoding="utf-8-sig")
            p["bugs"] = {name:(path.parent / name).read_text(encoding="utf-8-sig") for name in p["wrong"]}
            p["bugs_kind"] = p["wrong"]
            p["starter"] = styled(p,p["starter"])[0]
            p["solution"], p["params"] = styled(p,p["solution"])
            self.problems[p["id"]] = p
        self.problems = dict(sorted(self.problems.items(),key=lambda item:(LEVELS.index(item[1]["difficulty"]),item[1]["order"])))

