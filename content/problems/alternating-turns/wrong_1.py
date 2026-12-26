def alternating_turns(root):
    best = 0
    def lengths(node):
        nonlocal best
        if not node:
            return -1, -1
        left = 1 + lengths(node.left)[0]
        right = 1 + lengths(node.right)[0]
        best = max(best, left, right)
        return left, right
    lengths(root)
    return best
