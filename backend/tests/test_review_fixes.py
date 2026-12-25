from joase_api import memory, review, runner


def test_replay_draws_an_indexed_string_with_its_pointers():
    code = "def f(s):\n    left = 0\n    right = len(s) - 1\n    while left < right:\n        if s[left] != s[right]:\n            return False\n        left += 1\n        right -= 1\n    return True"
    steps = runner.replay(code, "f", ["abba"])["steps"]
    assert steps[-1]["vars"]["s"] == {"t": "list", "v": list("abba")}
    assert {(p["name"], p["list"]) for p in steps[-1]["pointers"]} == {("left", "s"), ("right", "s")}


def test_replay_recognises_a_usual_stack_but_not_a_result_list():
    code = "def f(xs):\n    pile = []\n    out = []\n    for x in xs:\n        while pile and pile[-1] < x:\n            pile.pop()\n        pile.append(x)\n        out.append(len(pile))\n    return out"
    last = runner.replay(code, "f", [[3, 1, 2]])["steps"][-1]["vars"]
    assert last["pile"]["t"] == "stack" and last["out"]["t"] == "list"


def failure(kind, error, given):
    return dict(kind=kind, error=error, input=given, expected=1, actual=2)


def test_labels_name_the_likely_cause():
    assert memory.rule(failure("timeout", "Time limit exceeded.", [[1, 2]]), False) == "pointer_not_moved"
    assert memory.rule(failure("timeout", "Time limit exceeded.", [list(range(500))]), False) == "too_slow"
    assert memory.rule(failure("error", "IndexError: list index out of range", [[]]), True) == "missed_empty"
    assert memory.rule(failure("error", "IndexError: list index out of range", [[1, 2]]), False) == "off_by_one"


def test_a_later_failure_does_not_take_back_a_solved_problem(tmp_path):
    from joase_api.db import Store, progress
    with Store(tmp_path).connect() as db:
        review.after_submit(db, progress(db, "p"), True, "2026-12-25")
        review.after_submit(db, progress(db, "p"), False, "2026-12-26")
        assert progress(db, "p")["solved"] == 1


def test_opening_the_solution_first_means_solving_again_another_day(tmp_path):
    from joase_api.db import Store, progress
    with Store(tmp_path).connect() as db:
        progress(db, "p")
        db.execute("UPDATE progress SET help=4, revealed='2026-12-25' WHERE problem='p'")
        review.after_submit(db, progress(db, "p"), True, "2026-12-25")
        assert not progress(db, "p")["solved"]
        review.after_submit(db, progress(db, "p"), True, "2026-12-26")
        assert progress(db, "p")["solved"]


def test_error_messages_are_plain():
    def error(code):
        return runner.execute(code, "f", [dict(args=[1], expected=1)])["failure"]
    assert error("def f(x):\n    return (")["error"] == "SyntaxError: '(' was never closed"
    assert error("def f(x):\n    raise MemoryError")["error"] == "MemoryError"
    assert "already receives" in error("def f(x):\n    return input()")["error"]


def test_one_line_functions_keep_their_body():
    from joase_api import style
    assert style.solution("def f(x): return x", [dict(args=[1], expected=1)])[0] == "class Solution:\n    def f(self, x: int) -> int:\n        return x\n"


def test_a_known_wrong_answer_is_recognised_by_how_it_fails():
    failed = dict(tests_passed=3, failure=dict(kind="wrong_answer", input=[[1]], actual=0, expected=1))
    problem = dict(wrong={"a": "wrong_loop", "b": "misread"}, signs={"a": dict(run=None, submit=memory.sign(failed)), "b": dict(run=None, submit=[1, "wrong_answer", [[1]], 0, None])})
    assert memory.known(problem, "submit", failed) == "wrong_loop"
    assert memory.known(problem, "run", failed) is None and memory.known({}, "submit", failed) is None


def test_two_mistakes_that_fail_the_first_test_alike_are_told_apart():
    def run(code):
        return runner.execute(code, "f", [dict(args=[[1]], expected=[1]), dict(args=[[1, 2]], expected=[1, 2])])
    nothing, short = "def f(x): return []", "def f(x): return x[1:]"
    signs = {n: dict(submit=memory.sign(run(c))) for n, c in (("a", nothing), ("b", short))}
    problem = dict(wrong={"a": "wrong_return", "b": "off_by_one"}, signs=signs)
    assert memory.known(problem, "submit", run("def f(y):\n    return list()")) == "wrong_return"
    assert memory.known(problem, "submit", run("def f(y):\n    return y[1:]")) == "off_by_one"


def test_slow_on_a_huge_number_is_too_slow():
    assert memory.rule(failure("timeout", "Time limit exceeded.", [10**16]), False) == "too_slow"


def test_replay_draws_a_string_that_is_walked_through():
    code = "def f(s):\n    n = 0\n    for i, c in enumerate(s):\n        n += 1\n    return n"
    assert runner.replay(code, "f", ["ab"])["steps"][-1]["vars"]["s"]["t"] == "list"


def test_the_same_mistake_in_another_topic_is_remembered(tmp_path):
    from joase_api.db import Store
    with Store(tmp_path).connect() as db:
        for n, (problem, topic, label) in enumerate([("a", "arrays", "off_by_one"), ("b", "heap", "off_by_one"), ("c", "trees", "misread"), ("now", "heap", "off_by_one")], 1):
            db.execute("INSERT INTO attempts(id,problem,topic,title,at,day,code,diff,mode,passed,help,label,ms) VALUES(?,?,?,?,'x','2026-12-25','','','submit',0,0,?,1)", (n, problem, topic, problem, label))
        found = memory.matches(db, db.execute("SELECT * FROM attempts WHERE id=4").fetchone())
        assert [m["title"] for m in found] == ["b", "a"]  # same topic first, another kind of mistake never
