def path_to_a_leaf(root, target):
    if not root:
        return False
    if not root.left and not root.right:
        return root.val == target
    rest = target - root.val
    return path_to_a_leaf(root.left, rest) or path_to_a_leaf(root.right, rest)
