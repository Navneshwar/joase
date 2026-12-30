from joase_api import check_content
from joase_api.runner import execute


def test_only_a_time_limit_gets_a_second_try(monkeypatch):
    tests = [dict(args=[1], expected=1, visible=True)]
    good = execute("def f(x): return x", "f", tests, "exact")
    slow = execute("def f(x):\n while True: pass", "f", tests, "exact")
    wrong = execute("def f(x): return 2", "f", tests, "exact")
    for first, passed, calls in ((slow, True, 2), (wrong, False, 1), (good, True, 1)):
        runs = [first, good]
        monkeypatch.setattr(check_content, "execute", lambda *a: runs.pop(0))
        assert check_content.right("", "f", tests, "exact")["passed"] is passed and len(runs) == 2 - calls
