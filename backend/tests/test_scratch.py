"""The scratchpad runs whole programs the way Python does."""
from test_learning import client, loaded  # noqa: F401


def go(c, code, text="", lang="python", path=""):
    r = c.post("/api/scratch" + path, json=dict(code=code, input=text, lang=lang))
    assert r.status_code == 200
    return r.json()


def test_programs_from_class(client):  # noqa: F811
    r = go(client, "name = input('Name? ')\nfor i in range(int(input())):\n    print('Hi', name)\nif __name__ == '__main__':\n    print('end')", "Ann\n2")
    assert r["output"].replace("\r", "") == "Name? Ann\n2\nHi Ann\nHi Ann\nend\n" and r["error"] is None
    assert "more input" in go(client, "input()")["error"]
    r = go(client, "print('a')\nx = [1]\nprint(x[3])")
    assert r["output"].startswith("a") and r["line"] == 3 and "IndexError" in r["error"]
    assert "SyntaxError" in go(client, "for x in")["error"] and "5 seconds" in go(client, "while True: pass")["error"]
    assert go(client, "from dataclasses import dataclass\n@dataclass\nclass P:\n    x: int = 1\nprint(P())\nimport sys; sys.exit()")["output"].startswith("P(x=1)")
    assert "NameError" in go(client, "print(Counter('a'))")["error"]  # as in real Python: the import is missing
    assert go(client, "")["error"] is None
    assert go(client, "import sys\nprint(sum(int(x) for x in sys.stdin))", "3\n4")["output"].strip() == "7"
    assert "belongs to Python itself" in go(client, "import numpy")["error"]


def test_watching_a_program(client):  # noqa: F811
    code = "import math\ndef double(n):\n    return n * 2\ntotal = 0\nfor k in [3, 4]:\n    total += double(k)\nprint(total)"
    r = go(client, code, path="/watch")
    assert r["error"] is None and r["steps"][-1]["vars"]["total"]["v"] == "14" and "math" not in r["steps"][-1]["vars"] and "double" not in r["steps"][-1]["vars"]
    assert any(s["calls"] == ["double(3)"] for s in r["steps"])
    assert go(client, "x = 1 / 0", path="/watch")["error"] == "division by zero"
    assert go(client, "n = int(input())\nn += 1", "4", path="/watch")["steps"][-1]["vars"]["n"]["v"] == "4"


def test_own_node_classes_are_drawn(client):  # noqa: F811
    code = "class Node:\n    def __init__(self, data):\n        self.data = data\n        self.next = None\nhead = Node(5)\nhead.next = Node(7)\ncur = head\ncur = cur.next\nprint(cur.data)"
    r = go(client, code, path="/watch")
    last = r["shapes"][r["steps"][-1]["shape"]]
    assert [b[1] for b in last["boxes"]] == ["5", "7"] and sorted(sum(last["marks"].values(), [])) == ["cur", "head"]
    tree = "class T:\n    def __init__(self, v, l=None, r=None):\n        self.value, self.left, self.right = v, l, r\nroot = T(1, T(2), T(3))\nx = 0"
    r = go(client, tree, path="/watch")
    assert len(r["shapes"][-1]["boxes"]) == 3


def test_sql_scripts(client):  # noqa: F811
    r = go(client, "CREATE TABLE A (x INT, y TEXT);\nINSERT INTO A VALUES (1, 'a'), (2, 'b'), (3, 'a');\nSELECT y, COUNT(*) AS n FROM A GROUP BY y ORDER BY n DESC;", lang="sql")
    assert r["stages"][-1]["rows"] == [["a", 2], ["b", 1]] and len(r["stages"]) >= 3 and r["error"] is None
    assert "no such table" in go(client, "SELECT * FROM nowhere", lang="sql")["error"]
    assert go(client, "ATTACH 'x.db' AS y", lang="sql")["error"] and go(client, "", lang="sql")["error"]
