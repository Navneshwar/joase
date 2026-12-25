import argparse
import asyncio
import os
from pathlib import Path
import socket
import sys
import threading

import uvicorn

from . import ollama
from .db import settings
from .main import create_app


async def serve(args):
    app = create_app(args.data,args.content,os.environ["JOASE_TOKEN"])
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",args.port))
        server = uvicorn.Server(uvicorn.Config(app,log_level="warning",access_log=False))
        task = asyncio.create_task(server.serve(sockets=[sock]))
        while not server.started and not task.done():
            await asyncio.sleep(.01)
        if server.started:
            print(f"JOASE_READY {sock.getsockname()[1]}",flush=True)
            def monitor():
                while os.read(sys.stdin.fileno(),4096):
                    pass
                server.should_exit = True
            threading.Thread(target=monitor,daemon=True).start()
            # In the background: a sleeping USB drive can take seconds to answer.
            with app.state.store.connect() as db:
                cfg = settings(db)
            threading.Thread(target=ollama.begin,args=(cfg,),daemon=True).start()
        await task


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=0)
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--content",type=Path,required=True)
    asyncio.run(serve(parser.parse_args()))

