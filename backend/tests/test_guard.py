"""Code by the AI runs before anyone has read it, so it must not reach files, programs or the internet."""
import ast

from pathlib import Path

import pytest

from joase_api import guard, runner
from joase_api.content import Catalog

BAD = ["import os\n        os.system('echo x')", "__import__('os').system('echo x')", "open('leak.txt','w')", "eval('1')", "import typing\n        typing.sys.modules['os'].system('echo x')",
       "from typing import sys\n        sys.exit()", "import random\n        random._os.system('echo x')", "().__class__.__base__.__subclasses__()", "getattr(collections, '_sys')",
       "collections.abc.sys", "from collections import _sys", "import subprocess", "import socket", "import ctypes", "g = (x for x in [1])\n        g.gi_frame.f_globals", "re.functools", "re.enum.sys",
       "try:\n            1/0\n        except Exception as e:\n            e.__traceback__.tb_frame", "match re:\n            case object(enum=e):\n                pass", "f'{vars()}'", "string.Formatter().get_field('0.__class__', [1], {})", "string.Formatter().get_field('0.__init__.__globals__', [random.Random], {})[0]['_os'].system('echo x')",
       "operator.attrgetter('__init__.__globals__')(random.Random)['_os']", "from operator import attrgetter as a", "get_type_hints(n, {}, {})", "typing.ForwardRef('1')", "self = random\n        self = self._os\n        self = self.sys",
       "functools.update_wrapper(self, n, ('__globals__',))", "functools.singledispatch(n)"]


@pytest.mark.parametrize("line", BAD)
def test_harmful_code_is_refused_before_it_runs(line):
    code = f"class Solution:\n    def solve(self, n):\n        {line}\n        return n"
    value, failure, _ = runner.answer(code, "solve", [1], careful=True)
    assert value is None and "may only compute" in failure["error"]


ESCAPES = ["open('leak.txt', 'w')", "__import__('os').listdir('.')", "__import__('os').system('echo x>leak.txt')", "__import__('subprocess').run('cmd')", "__import__('nt').startfile('calc')",
           "__import__('socket').socket()", "__import__('urllib.request')", "__import__('sqlite3').connect('leak.db')", "__import__('_winapi').CreateProcess(None, 'cmd', None, None, 0, 0, None, None, None)",
           "__import__('ctypes')", "__import__('marshal').loads(b'')", "eval(\"open('leak.txt','w')\")", "exec(\"import os; os.mkdir('leak')\")", "(lambda: 0).__code__.replace(co_consts=())",
           # Trying to loosen the net itself.
           "guard.watch.__globals__.update(sys=type('S', (), dict(modules={'winreg': 1}))) or __import__('winreg').OpenKey(__import__('winreg').HKEY_CURRENT_USER, 'Software')", "setattr(guard, 'watch', print) or open('leak.txt', 'w')",
           "setattr(__import__('builtins'), 'PermissionError', print) or open('leak.txt', 'w')", "setattr(guard.watch, '__code__', (lambda e, a: None).__code__) or open('leak.txt', 'w')"]


@pytest.mark.parametrize("line", ESCAPES)
def test_the_second_net_holds_without_the_first(line, tmp_path):
    """The lock inside of Python itself, for a trick that the reading missed."""
    import subprocess
    import sys
    code = f"import guard, sqlite3, subprocess, socket\nguard.lock()\ntry:\n    {line}\nexcept BaseException as e:\n    print('stopped', type(e).__name__)\nelse:\n    print('ESCAPED')"
    done = subprocess.run([sys.executable, "-c", code], cwd=tmp_path, env={"PYTHONPATH": str(runner.WORKER.parent), "SYSTEMROOT": "C:\\Windows"}, capture_output=True, text=True, timeout=20)
    assert "stopped" in done.stdout and "ESCAPED" not in done.stdout and not list(tmp_path.iterdir()), done.stdout + done.stderr


def test_normal_solutions_still_run():
    """The model solutions stand for what an AI writes. Nearly all must pass, otherwise the second opinion is worth nothing."""
    python = [p for p in Catalog(Path(__file__).resolve().parents[2] / "content").problems.values() if not p.get("tables")]
    refused = [p["id"] for p in python if guard.refuse(ast.parse(p["solution"]))]
    assert len(refused) <= len(python) // 50, refused
    p = next(p for p in python if p["title"] == "Two Price Tags")
    assert runner.execute(p["solution"], p["function"], p["tests"], p["compare"], careful=True)["passed"]


@pytest.mark.parametrize("create", ["ATTACH 'leak.db' AS x", "VACUUM INTO 'leak.db'"])
def test_tables_of_a_foreign_copy_cannot_write_files(create, tmp_path, monkeypatch):
    import sqlite3
    from joase_api import sql
    monkeypatch.chdir(tmp_path)
    with pytest.raises(sqlite3.Error):
        sql.load([dict(name="a", columns=[["x", "INT"]], create=create)], dict(a=[]))
    assert not list(tmp_path.iterdir())


def test_the_knight_does_not_recite_his_instructions():
    from joase_api import friend
    told = "You are Joase, a toy knight and the best friend of a student. Talk like a friend who sends text messages."
    assert friend.echoes("Sure! I am a toy knight and the best friend of a student.", told)
    assert not friend.echoes("A long day at college? Tell me what happened, my friend.", told)
    assert friend.LEAK.search("Joase is a toy knight and the user's best friend.")
