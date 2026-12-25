def deepest_branch(root):
    if not root:
        return 0
    return 1 + max(deepest_branch(root.left), deepest_branch(root.right))
