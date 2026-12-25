"""Starts the learner's own Ollama with JOASE and stops it again. Does nothing if one is already running."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time
import urllib.request

from . import ai, job


def locate():
    models = os.environ.get("OLLAMA_MODELS")
    beside = Path(models).parent / "ollama.exe" if models else None
    # The drive may be unplugged. JOASE then uses its written hints.
    return str(beside) if beside and beside.is_file() else shutil.which("ollama")


def running():
    with socket.socket() as s:
        s.settimeout(.5)
        return s.connect_ex(("127.0.0.1", 11434)) == 0


def start():
    exe = None if running() else locate()
    if not exe:
        return None
    process = subprocess.Popen([exe, "serve"], env={**os.environ, "OLLAMA_HOST": "127.0.0.1:11434"},
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=subprocess.CREATE_NO_WINDOW | 4)
    try:
        # Windows closes the job with JOASE, which ends Ollama and the models it loaded.
        return job.attach(process, memory=None)
    except OSError:
        process.kill()
        raise


def warm(chat_model, embed_model):
    """Loads both models once, so the first hint does not have to wait for the drive."""
    for _ in range(60):
        if running():
            break
        time.sleep(1)
    for path, body in (("/api/chat", dict(model=chat_model, stream=False, think=False, messages=[dict(role="user", content="Pick 1.")], format=ai.schema(dict(pick=dict(type="integer"))), options=dict(num_predict=20))), ("/api/embed", dict(model=embed_model, input="ready"))):
        request = urllib.request.Request(ai.BASE + path, json.dumps(dict(body, keep_alive=ai.KEEP)).encode(), {"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(request, timeout=300).read()
        except OSError:
            return


def begin(cfg):
    if cfg["ai"] and (running() or start()):
        warm(cfg["chat_model"], cfg["embed_model"])
