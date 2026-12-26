"""For code that the AI wrote and nobody has read yet. Text pasted into the notes can trick a model into writing something harmful,
so this code may only compute: no files, no programs, no internet. The learner's own code runs without these limits.

Two nets. refuse() reads the code first and turns down what it does not need. lock() then holds inside of Python itself, for every trick the
reading missed. It has no switch: once on, it stays on until the process ends."""
import ast
import sys

MODULES = {"typing", "collections", "functools", "itertools", "heapq", "bisect", "math", "random", "re", "string", "operator"}
NAMES = {"eval", "exec", "compile", "open", "input", "globals", "locals", "vars", "getattr", "setattr", "delattr", "breakpoint", "help", "exit", "quit", "memoryview",
         # These find or run things by a name written as text, where this reading cannot see it.
         "attrgetter", "methodcaller", "Formatter", "get_type_hints", "ForwardRef", "update_wrapper", "wraps", "singledispatch", "singledispatchmethod", "partialmethod"}
# Many modules hold others, as in typing.sys. These names are also normal methods or fields, such as items.copy().
HARMLESS = {"copy", "queue", "string", "token", "code", "test", "numbers"}
# Ways from a running function or an error to everything else in Python.
INSIDE = {"gi_frame", "cr_frame", "ag_frame", "gi_code", "cr_code", "ag_code", "tb_frame", "tb_next", "f_back", "f_globals", "f_locals", "f_builtins", "f_code"}


def refuse(tree):
    """Why this code must not run, or None."""
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names]
            if isinstance(node, ast.ImportFrom) and (node.level or node.module not in MODULES or any(n in sys.stdlib_module_names | NAMES or n.startswith("_") for n in names)):
                return "import"
            if isinstance(node, ast.Import) and not all(n in MODULES for n in names):
                return "import"
        elif isinstance(node, ast.Name) and (node.id in NAMES or node.id.startswith("__")):
            return node.id
        # Also on self: any function can name its first value self and be given a module.
        elif isinstance(node, ast.Attribute) and (node.attr in INSIDE | NAMES or node.attr.startswith("_") or node.attr in sys.stdlib_module_names - HARMLESS):
            return node.attr
        elif isinstance(node, ast.MatchClass):
            return "match"  # its patterns read fields by name
    return None


def watch(event, args):
    # The names stand here and not in a variable, which code could change. Everything allowed is loaded already, so nothing new is imported.
    if event in ("exec", "compile", "sys._getframe", "sys._getframemodulename", "builtins.id", "array.__new__"):
        return
    raise PermissionError(f"Code by the AI may only compute. This wanted: {event}.")


def lock():
    """From now on this process can open nothing and start nothing. What it still has to write must be open already."""
    # In a phone or browser the whole of Python is closed off already, and its process goes on to the next run.
    if sys.platform != "emscripten":
        sys.addaudithook(watch)
