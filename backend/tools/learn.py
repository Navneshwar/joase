"""Prints what a solution returns for each input, one line per test. Used by build_pack.py."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "joase_api"))
import nodes
import sql
import worker

p = json.loads(sys.stdin.buffer.read())
if p.get("tables"):
    fn = sql.query(p["tables"], p["code"], p.get("after"))
else:
    scope = {"__name__": "__learner__"}
    exec(worker.READY, scope)
    scope.update(ListNode=nodes.ListNode, TreeNode=nodes.TreeNode)
    exec(compile(p["code"], "solution", "exec"), scope)
    fn = scope[p["function"]]
for args in p["inputs"]:
    args = [nodes.build(v, k) for v, k in zip(args, p.get("kinds") or [None] * len(args))]
    out = fn(*args)
    out = nodes.flat(args[0] if p["compare"] == "mutated_first_arg" else out)
    if p.get("nodes_out") and out is None:
        out = []
    print(json.dumps(out, allow_nan=False), flush=True)
