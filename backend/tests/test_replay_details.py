from joase_api.runner import execute, replay


def test_stack_mixed_operations():
    code = "def f(xs):\n xs.append(2)\n y=sum(xs)\n return y"
    assert replay(code,"f",[[1]])["steps"][-1]["vars"]["xs"]["t"]=="list"


def test_ambiguous_pointer_omitted_from_whole_replay():
    code = "def f(a,b):\n i=0\n n=a[i]\n n+=b[i]\n return n"
    assert all(not step["pointers"] for step in replay(code,"f",[[1],[2]])["steps"])


def test_output_is_shared_and_result_is_independent():
    code = "import os\ndef f():\n os.write(1,b'a'*32768)\n os.write(2,b'b'*33000)\n return 1"
    r = execute(code,"f",[dict(args=[],expected=1)])
    assert r["failure"]["kind"]=="output" and len(r["stdout"])==65536


def test_comparisons():
    case = dict(args=[[1,2]],expected=[2,1])
    assert execute("def f(x): x.reverse()","f",[case],"mutated_first_arg")["passed"]
    assert execute("def f(x): return x","f",[case],"return_unordered")["passed"]


def test_earliest_failure_survives_output_limit():
    code = "def f(x):\n if x: print('x'*70000)\n return 0"
    r = execute(code,"f",[dict(args=[0],expected=1),dict(args=[1],expected=2)])
    assert r["failure"]["input"]==[0] and r["failure"]["kind"]=="wrong_answer"

