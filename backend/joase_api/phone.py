"""JOASE without Windows: the same backend inside a phone or a browser page, on Python compiled to WebAssembly (Pyodide).
There is no server, no process and no thread here. engine.js sends each request to call(), and learner code goes to a second worker."""
import asyncio
import json
import sys
import types

LIMIT = 12  # seconds. Python in a phone's web view is several times slower than on a PC.
app = None


def stand_in(name, **parts):
    module = sys.modules[name] = types.ModuleType(name)
    vars(module).update(parts)
    return module


def prepare(ask):
    """Replaces what a phone does not have. Must run before the backend is imported. ask(path, body) reaches the model."""
    import starlette.concurrency

    async def at_once(fn, *args, **kw):
        return fn(*args, **kw)
    starlette.concurrency.run_in_threadpool = at_once

    # The model answers several times slower on a phone than on a graphics card, so short waits get longer.
    wait_for, timeout = asyncio.wait_for, asyncio.timeout
    asyncio.wait_for = lambda job, seconds: wait_for(job, max(seconds, min(seconds * 4, 180)))
    asyncio.timeout = lambda seconds: timeout(max(seconds, min(seconds * 4, 180)))

    class HTTPError(Exception):
        pass

    class ConnectError(HTTPError):
        pass

    class Answer:
        def __init__(self, text):
            self.text = text

        def raise_for_status(self):
            pass

        def json(self):
            return json.loads(self.text)

    class AsyncClient:
        def __init__(self, **_):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            pass

        async def post(self, path, json=None):
            sent = sys.modules["json"].dumps(json)
            try:
                return Answer(await ask(path, sent))
            except Exception as exc:  # the page gives no more than a text
                raise (ConnectError if "no model" in str(exc) else HTTPError)(str(exc)) from None

        async def get(self, path):
            return await self.post(path)
    stand_in("httpx", HTTPError=HTTPError, ConnectError=ConnectError, AsyncClient=AsyncClient, Timeout=lambda *a, **k: None)
    stand_in("joase_api.job")
    stand_in("joase_api.ollama", running=lambda: True, warm=lambda *_: None)


def begin(data, content, ask, run):
    """run(text) gives the finished run of worker.py as text. It blocks, as a child process would."""
    global app
    prepare(ask)
    from . import runner

    def start(payload):
        r = json.loads(run(json.dumps(payload), LIMIT))
        return r["output"].encode("utf8", "replace"), r["issue"], r["ms"], r["files"]
    runner.start, runner.LIMIT = start, LIMIT
    from .main import create_app
    app = create_app(data, content, "phone")


async def call(method, path, body=None):
    """One request. Returns [status, text] as soon as the answer is complete; background work goes on after it."""
    path, _, query = path.partition("?")
    from urllib.parse import unquote
    done = asyncio.get_running_loop().create_future()
    sent, status, parts = False, 500, []

    async def receive():
        nonlocal sent
        if sent:
            await asyncio.Event().wait()  # the page never hangs up
        sent = True
        return dict(type="http.request", body=(body or "").encode("utf8"), more_body=False)

    async def send(message):
        nonlocal status
        if message["type"] == "http.response.start":
            status = message["status"]
        elif message["type"] == "http.response.body":
            parts.append(message.get("body", b""))
            if not message.get("more_body") and not done.done():
                done.set_result(None)
    scope = dict(type="http", asgi=dict(version="3.0", spec_version="2.3"), http_version="1.1", method=method, scheme="http",
                 path="/api" + unquote(path), raw_path=("/api" + path).encode(), root_path="", query_string=query.encode(),
                 headers=[(b"host", b"localhost"), (b"x-joase-token", b"phone"), (b"content-type", b"application/json")],
                 client=("127.0.0.1", 1), server=("localhost", 80), state={})
    task = asyncio.ensure_future(app(scope, receive, send))
    running.add(task)
    task.add_done_callback(running.discard)
    await asyncio.wait([task, done], return_when=asyncio.FIRST_COMPLETED)
    if not done.done():
        task.result()
        raise RuntimeError("No answer.")
    return [status, b"".join(parts).decode("utf8")]


running = set()  # asyncio itself does not keep background work alive


def deepen():
    """The compiled lru_cache uses up the small stack of a web page after some 900 nested calls and ends Python with it.
    Python brings the same cache written in Python, and there the depth has no such end. Call once, before learner code."""
    import functools
    import importlib.util
    compiled = sys.modules["_functools"]
    sys.modules["_functools"] = None
    try:
        spec = importlib.util.find_spec("functools")
        plain = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plain)
    finally:
        sys.modules["_functools"] = compiled
    functools.lru_cache, functools.cache = plain.lru_cache, plain.cache


def hold(nodes):
    """Freeing a chain of linked nodes frees the next one inside of the one before, which also uses up that stack.
    So every node is kept until the run is over and then taken out of its chain. Gives the function that does this."""
    kept = []

    def noted(build):
        def __init__(self, *given, **named):
            build(self, *given, **named)
            kept.append(self)
        return __init__
    for kind in (nodes.ListNode, nodes.TreeNode):
        kind.__init__ = noted(kind.__init__)

    def release():
        for node in kept:
            vars(node).clear()
        kept.clear()
    return release


class Box:
    """Stands for the folder that worker.py reads and writes. Each file goes out at once, so a stopped run still leaves its last state."""
    def __init__(self, text, post):
        self.text, self.post = text, post

    def __truediv__(self, name):
        return types.SimpleNamespace(read_text=lambda **_: self.text, write_text=lambda text, **_: self.post(name, text))


release = None


def learner(worker, text, post):
    """Runs worker.py here and puts every module back afterwards, whatever the learner's code changed."""
    global release
    release = release or hold(worker.nodes)
    kept = {name: (module, dict(vars(module))) for name, module in list(sys.modules.items()) if isinstance(module, types.ModuleType)}
    depth = sys.getrecursionlimit()
    try:
        worker.main(Box(text, post))
    finally:
        sys.settrace(None)
        release()
        sys.setrecursionlimit(depth)
        for name in [n for n in sys.modules if n not in kept]:
            del sys.modules[name]
        for name, (module, parts) in kept.items():
            sys.modules[name] = module
            now = vars(module)
            for extra in now.keys() - parts.keys():
                del now[extra]
            now.update(parts)
