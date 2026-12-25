def twin_trees(first, second):
    if not first or not second:
        return first is second
    return first.val == second.val and twin_trees(first.left, second.left) and twin_trees(first.right, second.right)
