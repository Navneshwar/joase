import pytest

from joase_api import custom, runner
from test_backend import client  # noqa: F401

SITE = "class Solution:\n    def pairSum(self, nums: List[int], goal: int) -> List[int]:\n        "
BODY = dict(title="Pair", statement="Find two.", code=SITE, tests="pairSum([2, 7], 9) == [0, 1]\n\n# note\npairSum(nums=[3, 3], goal=6) == [0, 1]\npairSum([1, 4, 6], 10) == [1, 2]", any_order=True)
GOOD = "def pairSum(nums, goal):\n    for i in range(len(nums)):\n        for j in range(i):\n            if nums[i] + nums[j] == goal:\n                return [i, j]"


def test_add_solve_and_delete(client):  # noqa: F811
    pid = client.post("/api/own", json=BODY).json()["id"]
    shown = client.get(f"/api/problems/{pid}").json()
    assert shown["starter"] == "class Solution:\n    def pairSum(self, nums: List[int], goal: int) -> List[int]:\n        pass\n" and shown["params"] == ["nums", "goal"] and shown["hint_steps"] == 3 and len(shown["examples"]) == 2
    result = client.post(f"/api/problems/{pid}/run", json=dict(code=GOOD, mode="submit")).json()
    assert result["passed"] and result["tests_total"] == 3
    for _ in range(4):
        assert client.post(f"/api/problems/{pid}/hint").json()["step"] <= 3
    failed = client.post(f"/api/problems/{pid}/run", json=dict(code="def pairSum(a, b): return []", mode="submit")).json()
    assert client.post(f"/api/attempts/{failed['attempt_id']}/pointer").json()["text"]
    assert [r["id"] for r in client.get("/api/own").json()] == [pid]
    assert client.delete(f"/api/own/{pid}").is_success and client.get("/api/own").json() == []
    assert client.get("/api/journal").is_success and client.get("/api/state").is_success
    assert client.delete("/api/own/echo").status_code == 409


@pytest.mark.parametrize("change,message", [
    (dict(code="hello"), "should look like"), (dict(code="def f(): pass"), "at least one input"),
    (dict(tests=""), "No examples found"), (dict(statement="Example 1:\nInput: nums = [1\nOutput: [0]"), "could not be read"), (dict(tests="other([1], 2) == 1\n"), "calls other"),
    (dict(tests="pairSum([1]) == 1\n"), "needs 2 inputs"), (dict(tests="pairSum([1], open('x')) == 1\n"), "use only"),
    (dict(tests="__import__('os').getcwd() == 1"), "should look like"), (dict(link="javascript:alert(1)"), "https"), (dict(title=" "), "title")])
def test_clear_messages(client, change, message):  # noqa: F811
    response = client.post("/api/own", json=BODY | change)
    assert response.status_code == 422 and message in response.json()["detail"]


def test_own_problems_survive_a_restart(tmp_path):
    import json
    from joase_api.db import Store
    from joase_api.main import create_app
    from test_backend import ROOT
    from fastapi.testclient import TestClient
    p = custom.build("T", "S", "def f(x):", "f(1) == 1\nf(2) == 2", "", False)
    with Store(tmp_path).connect() as db:
        db.execute("INSERT INTO custom(id,data) VALUES(?,?)", (p["id"], json.dumps(p)))
    with TestClient(create_app(tmp_path, ROOT, "t"), base_url="http://localhost", headers={"X-Joase-Token": "t"}) as c:
        assert c.get("/api/own").json()[0]["title"] == "T"


PAGE = """7. Shelf Gap
Easy
Topics
Companies
Books on a shelf have widths. Return the positions of the two books whose widths add up to `gap`.

You may use each book once.

Example 1:

Input: widths = [4,9,1], gap = 13
Output: [0,1]
Explanation: 4 + 9 fills the gap.
Example 2:

Input: widths = [3,3], gap = 6
Output: [0,1]

Constraints:

-5 <= widths[i] <= 100
Only one answer exists.

Follow up: Can you do it in one pass?
"""
FILL = "class Solution:\n    def shelfGap(self, widths: List[int], gap: int) -> List[int]:\n        "


def test_a_pasted_page_becomes_a_problem(client):  # noqa: F811
    pid = client.post("/api/own", json=dict(statement=PAGE, code=FILL, tests="shelfGap([1, 2, 3], 5) == [1, 2]")).json()["id"]
    p = client.get(f"/api/problems/{pid}").json()
    assert (p["title"], p["difficulty"]) == ("7. Shelf Gap", "easy")
    assert p["statement"].startswith("Books on a shelf") and "Topics" not in p["statement"] and "Example" not in p["statement"]
    assert p["examples"] == [dict(input=[[4, 9, 1], 13], output=[0, 1], why="4 + 9 fills the gap."), dict(input=[[3, 3], 6], output=[0, 1], why="")]
    assert p["constraints"] == ["-5 <= widths[i] <= 100", "Only one answer exists."]
    code = FILL + "seen = {}\n        for i, w in enumerate(widths):\n            if gap - w in seen:\n                return [seen[gap - w], i]\n            seen[w] = i"
    r = client.post(f"/api/problems/{pid}/run", json=dict(code=code, mode="submit")).json()
    assert r["passed"] and r["tests_total"] == 3
    trace = client.post(f"/api/problems/{pid}/trace", json=dict(code=code)).json()
    assert trace["steps"] and not trace["error"] and "self" not in trace["steps"][-1]["vars"]


def solve(client, page, start, body):  # noqa: F811
    made = client.post("/api/own", json=dict(title="T", statement=page, code=start))
    assert made.is_success, made.text
    pid = made.json()["id"]
    return client.post(f"/api/problems/{pid}/run", json=dict(code=start + body, mode="submit")).json(), client.post(f"/api/problems/{pid}/trace", json=dict(code=start + body)).json()


def test_linked_lists_trees_and_changes_in_place(client):  # noqa: F811
    result, trace = solve(client, "Turn it round.\nInput: head = [1,2,3]\nOutput: [3,2,1]\nInput: head = []\nOutput: []",
        "# class ListNode:\n#     pass\nclass Solution:\n    def turn(self, head: Optional[ListNode]) -> Optional[ListNode]:\n        ",
        "last = None\n        while head:\n            head.next, last, head = last, head, head.next\n        return last")
    assert result["passed"], result
    assert trace["steps"][0]["vars"]["head"] == {"t": "list", "v": ["1", "2", "3"]}
    result, _ = solve(client, "Swap sides.\nInput: root = [4,2,7,null,3]\nOutput: [4,7,2,null,null,3]",
        "class Solution:\n    def swap(self, root: Optional[TreeNode]) -> Optional[TreeNode]:\n        ",
        "if root:\n            root.left, root.right = self.swap(root.right), self.swap(root.left)\n        return root")
    assert result["passed"], result
    result, _ = solve(client, "Double all, in place.\nInput: nums = [1,2]\nOutput: [2,4]",
        "class Solution:\n    def double(self, nums: List[int]) -> None:\n        ", "for i in range(len(nums)):\n            nums[i] *= 2")
    assert result["passed"], result
    result, _ = solve(client, "Loop.\nInput: head = [1]\nOutput: [1]", "class Solution:\n    def f(self, head: ListNode) -> ListNode:\n        ", "head.next = head\n        return head")
    assert result["failure"]["actual"] == [1, "loop"]


def test_built_in_problems_use_the_same_form():
    from joase_api import style
    code, names = style.solution("def f(a, b):\n    # why\n    return a\n", [dict(args=[[1], "x"], expected=True), dict(args=[[], "y"], expected=False)])
    assert code == "class Solution:\n    def f(self, a: List[int], b: str) -> bool:\n        # why\n        return a\n" and names == ["a", "b"]


def test_a_lesson_demo_can_use_a_linked_list(client):  # noqa: F811
    code = "def f(head):\n    node = head\n    while node:\n        node = node.next\n    return head"
    trace = client.post("/api/trace", json=dict(code=code, function="f", args=[[1, 2]], kinds=["list"])).json()
    assert not trace["error"] and trace["result"] == {"t": "list", "v": ["1", "2"]}


def test_built_in_linked_lists_show_their_type():
    from joase_api import style
    code, _ = style.solution("def f(head, k):\n    return head", [dict(args=[[1], 2], expected=[1])], ["list", None], "list")
    assert "def f(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:" in code and code.startswith("# A list node")


def test_a_pasted_type_hint_is_never_run():
    code = custom.signature("def f(a: __import__('os').system('echo hi'), b: 'List[int]', c: list[int] | None) -> print(1):")[2]
    assert "def f(self, a, b: List[int], c: list[int] | None):" in code


def test_a_double_click_unlocks_one_hint(client):  # noqa: F811
    first = client.post("/api/problems/echo/hint", json=dict(step=1)).json()
    assert client.post("/api/problems/echo/hint", json=dict(step=1)).json() == first
    assert len(client.get("/api/problems/echo").json()["hints"]) == 1
    assert client.post("/api/problems/echo/hint", json=dict(step=4)).json()["step"] == 2


def test_running_does_not_touch_the_draft(client):  # noqa: F811
    client.put("/api/problems/echo/draft", json=dict(code="newer text"))
    client.post("/api/problems/echo/run", json=dict(code="def solve(x): return x", mode="submit"))
    assert client.get("/api/problems/echo").json()["code"] == "newer text"


def test_deleting_everything_during_a_run_keeps_it_deleted(client, monkeypatch):  # noqa: F811
    from joase_api import main
    real = main.runner.execute

    def slow(*args):
        result = real(*args)
        assert client.request("DELETE", "/api/data", json=dict(confirm=True)).is_success
        return result
    monkeypatch.setattr(main.runner, "execute", slow)
    assert client.post("/api/problems/echo/run", json=dict(code="def solve(x): return 0", mode="submit")).status_code == 409
    assert not client.get("/api/export").json()["attempts"]


def test_a_method_that_calls_itself_uses_self():
    from joase_api import style
    code, _ = style.solution("def deep(root):\n    if not root:\n        return 0\n    return 1 + max(deep(root.left), deep(root.right))", [dict(args=[[1]], expected=1)], ["tree"])
    assert "max(self.deep(root.left), self.deep(root.right))" in code and code.startswith("# A tree node")


MIN_STACK = """155. Min Stack
Medium
Topics
Design a stack that supports push, pop and getting the smallest element.

Implement the MinStack class:

MinStack() initializes the stack object.
int getMin() gives the smallest element.

Example 1:

Input
["MinStack","push","push","getMin","pop","getMin"]
[[],[-2],[-3],[],[],[]]

Output
[null,null,null,-3,null,-2]

Explanation
MinStack minStack = new MinStack();
minStack.getMin(); // return -3

Constraints:

-231 <= val <= 231 - 1"""
MIN_CODE = """class MinStack:

    def __init__(self):


    def push(self, val: int) -> None:


    def pop(self) -> None:


    def getMin(self) -> int:


# Your MinStack object will be instantiated and called as such:
# obj = MinStack()"""
MIN_GOOD = """class MinStack:
    def __init__(self):
        self.items = []
    def push(self, val):
        self.items.append(val)
    def pop(self):
        self.items.pop()
    def getMin(self):
        return min(self.items)"""


def test_design_question_from_leetcode():
    p = custom.build("", MIN_STACK, MIN_CODE, 'MinStack(["MinStack", "push", "getMin"], [[], [1], []]) == [None, None, 1]', "", False)
    assert p["title"] == "155. Min Stack" and p["function"] == "MinStack" and len(p["tests"]) == 2 and "-> None" in p["starter"]
    run = lambda code: runner.execute(code, p["function"], p["tests"], p["compare"], p["kinds"])
    assert run(MIN_GOOD)["passed"]
    assert run(MIN_GOOD.replace("min(self.items)", "self.items[0]"))["failure"]["actual"] == [None, None, None, -2, None, -2]
    assert run("def MinStack(a, b): pass")["failure"]["error"] == "NameError: Define a class named MinStack."
    assert run(p["starter"])["failure"]["kind"] == "wrong_answer"
    shown = runner.replay(MIN_GOOD, p["function"], p["examples"][0]["input"], p["kinds"])
    assert shown["error"] is None and any("self.items" in s["vars"] for s in shown["steps"])
    again = custom.build(**custom.source(p))
    assert {k: v for k, v in again.items() if k != "id"} == {k: v for k, v in p.items() if k != "id"}


@pytest.mark.parametrize("change", [("[[],[-2],[-3],[],[],[]]", "[[],[-2]]"), ("-3,null,-2]", "-3]"), ('["MinStack",', '["Other",')])
def test_broken_design_examples_are_explained(change):
    with pytest.raises(ValueError):
        custom.build("", MIN_STACK.replace(*change), MIN_CODE, "", "", False)
