def matching_fringe(first, second):
    def leaves(root):
        stack = [root] if root else []
        while stack:
            node = stack.pop()
            if not node.left and not node.right:
                yield node.val
            stack.extend(c for c in (node.right, node.left) if c)
    return all(a == b for a, b in zip_longest(leaves(first), leaves(second)))
