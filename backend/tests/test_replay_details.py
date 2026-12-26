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



def test_own_node_classes_are_accepted():
    code = """class TreeNode:
    def __init__(self, x):
        self.val, self.left, self.right = x, None, None
def f(root):
    top = TreeNode(root.val + 1)
    top.left = root
    return top"""
    assert execute(code,"f",[dict(args=[[1]],expected=[2,1])],kinds=["tree"],nodes_out=True)["passed"]
    code = """class ListNode:
    def __init__(self, x):
        self.val = x
        self.next = None
def f(head):
    head.next.next = ListNode(9)
    return head"""
    assert execute(code,"f",[dict(args=[[1,2]],expected=[1,2,9])],kinds=["list"],nodes_out=True)["passed"]


def test_odd_values_do_not_stop_the_replay():
    code = "class ListNode:\n def __init__(self): self.next=None\ndef f(a):\n n=ListNode()\n x=10**5000\n return 1"
    r = replay(code,"f",[1])
    assert r["error"] is None and r["steps"][-1]["vars"]["x"]["v"]=="<huge number>"
    assert replay("def f(a):\n for i in range(99999): print('x'*99)","f",[1])["error"]=="It printed too much."
    assert replay("def f(h):\n h.next=h\n return 0","f",[[1]],["list"])["shapes"][-1]["boxes"]==[[0,"1",0]]
