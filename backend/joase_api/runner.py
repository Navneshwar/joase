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


def child(payload):
    output = bytearray()
    issue = None
    with tempfile.TemporaryDirectory() as directory:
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
                process.wait(timeout=max(.001, 5 - (time.monotonic() - started)))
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
        try:
            report = json.loads((folder / "result").read_text(encoding="utf8"))
        except (OSError, ValueError):
            report = {}
        if "trace" in payload:
            return report if report and not issue else dict(steps=[], result=None, truncated=False,
                                                            error=issue or "Replay stopped.")
        if issue or not report:
            # A terminated writer can leave its last file incomplete.
            for checkpoint in sorted(folder.glob("case-*"), reverse=True):
                try:
                    report = json.loads(checkpoint.read_text(encoding="utf8"))
                    break
                except (OSError, ValueError):
                    continue
        count = report.get("tests_passed", 0)
        cases = payload["tests"]
        failure = report.get("failure")
        if failure is None and (issue or not report.get("finished")):
            case = cases[min(report.get("case", 0), len(cases)-1)]
            messages = {"timeout":"Time limit exceeded.", "output":"Output limit exceeded."}
            failure = dict(kind=issue or "error", input=case["args"], expected=case["expected"],
                           actual=None, error=messages.get(issue, "The learner process stopped."), line=None)
        return dict(passed=failure is None, tests_passed=count, tests_total=len(cases),
                    failure=failure, stdout=output.decode("utf8","ignore"), ms=ms,
                    digest=None if issue else report.get("digest"),
                    small_only=report.get("small_only",False) and not issue)


def execute(code, function, tests, compare="return", kinds=None, nodes_out=False):
    return child(dict(code=code, function=function, tests=tests, compare=compare, kinds=kinds, nodes_out=nodes_out))


def replay(code, function, args, kinds=None):
    return child(dict(code=code, function=function, args=args, trace=True, kinds=kinds))

