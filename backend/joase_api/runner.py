import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time

from . import job

WORKER = Path(__file__).with_name("worker.py")
CAP = 65536
LIMIT = 5  # seconds
DEEP = "RecursionError: your code calls itself more often than this phone can take. Check the case that ends it, or use a loop."


def start(payload):
    """Runs worker.py in a process of its own. Gives what it printed, why it was stopped, the time, and the files it wrote."""
    output = bytearray()
    issue = None
    # A virus scanner can hold the folder for a moment. That must not spoil a good run.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as directory:
        folder = Path(directory)
        (folder / "request").write_text(json.dumps(payload), encoding="utf8")
        started = time.monotonic()
        process = subprocess.Popen([sys.executable, "-I", str(WORKER), directory],
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, bufsize=0, cwd=directory,
                                   creationflags=subprocess.CREATE_NO_WINDOW | 4)
        handle = None

        def drain():
            nonlocal issue
            while chunk := process.stdout.read(8192):
                room = CAP - len(output)
                output.extend(chunk[:room])
                if len(chunk) > room:
                    issue = "output"
                    process.kill()
                    break

        reader = threading.Thread(target=drain)
        try:
            handle = job.attach(process)
            reader.start()
            try:
                process.wait(timeout=max(.001, LIMIT - (time.monotonic() - started)))
            except subprocess.TimeoutExpired:
                issue = "timeout"
        finally:
            if handle:
                job.close(handle)  # Includes descendants holding the output pipe open.
            else:
                process.kill()
            process.wait()
            if reader.ident is not None:
                reader.join()
            process.stdout.close()
        ms = round(1000 * (time.monotonic() - started))
        files = {}
        for path in [folder / "result", *sorted(folder.glob("case-*"))[-2:]]:
            try:
                files[path.name] = path.read_text(encoding="utf8")
            except (OSError, ValueError):
                continue
    return bytes(output), issue, ms, files


def child(payload):
    output, issue, ms, files = start(payload)
    try:
        report = json.loads(files["result"])
    except (KeyError, ValueError):
        report = {}
    if "script" in payload and "trace" not in payload:
        stopped = dict(timeout=f"It was not finished after {LIMIT} seconds, so I stopped it.", output="It printed too much, so I stopped it.", deep=DEEP).get(issue, "Python stopped without a word.")
        return dict(dict(error=stopped, line=None) if issue or not report else report, output=output.decode("utf8", "replace"), ms=ms)
    if "count" in payload:
        return report.get("steps",[])
    if "trace" in payload:
        return report if report and not issue else dict(steps=[], stages=[], result=None, truncated=False,
                                                        error=dict(timeout="It took too long.", output="It printed too much.", deep=DEEP).get(issue, "Replay stopped."))
    if issue or not report:
        # A terminated writer can leave its last file incomplete.
        for name in sorted((n for n in files if n.startswith("case-")), reverse=True):
            try:
                report = json.loads(files[name])
                break
            except ValueError:
                continue
    count = report.get("tests_passed", 0)
    cases = payload["tests"]
    failure = report.get("failure")
    if failure is None and (issue or not report.get("finished")):
        case = cases[min(report.get("case", 0), len(cases)-1)]
        messages = {"timeout":"Time limit exceeded.", "output":"Output limit exceeded.", "deep":DEEP}
        failure = dict(kind="error" if issue in (None, "deep") else issue, input=case["args"], expected=case["expected"],
                       actual=None, error=messages.get(issue, "The learner process stopped."), line=None)
    return dict(passed=failure is None, tests_passed=count, tests_total=len(cases),
                failure=failure, stdout=output.decode("utf8","ignore"), ms=ms,
                digest=None if issue else report.get("digest"),
                small_only=report.get("small_only",False) and not issue)


def execute(code, function, tests, compare="return", kinds=None, nodes_out=False, tables=None, after=None, careful=False):
    """careful: for code that the AI wrote. It may only compute, see guard.py."""
    return child(dict(code=code, function=function, tests=tests, compare=compare, kinds=kinds, nodes_out=nodes_out, tables=tables, after=after, careful=careful))


def answer(code, function, args, compare="return", kinds=None, nodes_out=False, tables=None, after=None, careful=False):
    """What the code gives for these inputs: (value, failure, printed text)."""
    # No code returns this text, so the run always fails and reports its value.
    expected = [["\0"]] if tables else "\0"
    r = execute(code, function, [dict(args=args, expected=expected, visible=True)], compare, kinds, nodes_out, tables, after, careful)
    f = r["failure"]
    return (f["actual"], None, r["stdout"]) if f and f["kind"] == "wrong_answer" else (None, f, r["stdout"])


def replay(code, function, args, kinds=None, tables=None, after=None):
    return child(dict(code=code, function=function, args=args, trace=True, kinds=kinds, tables=tables, after=after))


def count(code, function, inputs, kinds=None):
    """Lines run for each input. None where the code failed or needed too many."""
    found = child(dict(code=code, function=function, inputs=inputs, count=True, tests=[], kinds=kinds))
    return found + [None] * (len(inputs) - len(found))


def script(code, lines, trace=False):
    """A whole program, not one function."""
    return child(dict(code=code, function="", script=True, lines=lines, tests=[], **(dict(trace=True) if trace else {})))
