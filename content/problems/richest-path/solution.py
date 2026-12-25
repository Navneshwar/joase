def richest_path(root):
    best = -inf

    def arm(node):
        nonlocal best
        if not node:
            return 0
        # An arm that costs more than it brings is left out.
        left, right = max(0, arm(node.left)), max(0, arm(node.right))
        best = max(best, left + node.val + right)
        return node.val + max(left, right)

    arm(root)
    return best
