def new_floor_in_tree(root, value, depth):
    if depth == 1:
        return TreeNode(value, root)
    level = [root]
    for _ in range(depth - 1):
        level = [child for node in level for child in (node.left, node.right) if child]
    for node in level:
        node.left = TreeNode(value, node.left)
        # The old right side stays on the right.
        node.right = TreeNode(value, None, node.right)
    return root
