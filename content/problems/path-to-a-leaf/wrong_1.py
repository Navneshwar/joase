def path_to_a_leaf(root, target):
    if not root:
        return False
    if root.val == target:
        return True
    rest = target - root.val
    return path_to_a_leaf(root.left, rest) or path_to_a_leaf(root.right, rest)
