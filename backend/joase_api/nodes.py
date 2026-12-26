"""Linked lists and trees, written as plain lists the way coding sites show them."""


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def build(value, kind):
    if value is None or kind is None:
        return value
    if kind == "lists":
        return [build(v, "list") for v in value]
    if kind == "list":
        head = None
        for v in reversed(value):
            node = ListNode(v)
            node.next = head
            head = node
        return head
    nodes = [None if v is None else TreeNode(v) for v in value]
    children = iter(nodes[1:])
    for node in nodes:
        if node:
            node.left = next(children, None)
            node.right = next(children, None)
    return nodes[0] if nodes else None


def flat(value):
    """Back to plain lists. Stops at a loop instead of running forever."""
    if isinstance(value, ListNode):
        out, seen = [], set()
        while isinstance(value, ListNode) and id(value) not in seen:
            seen.add(id(value))
            out.append(getattr(value, "val", None))
            value = value.next
        return out + (["loop"] if value else [])
    if isinstance(value, TreeNode):
        out, row, seen = [], [value], set()
        while row:
            node = row.pop(0)
            if not isinstance(node, TreeNode) or id(node) in seen:
                out.append(None if node is None else "loop")
                continue
            seen.add(id(node))
            out.append(getattr(node, "val", None))
            row += [node.left, node.right]
        while out and out[-1] is None:
            out.pop()
        return out
    return [flat(v) for v in value] if isinstance(value, list) else value
