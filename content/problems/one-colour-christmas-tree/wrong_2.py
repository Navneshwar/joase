def one_colour_christmas_tree(root):
    return all(not child or child.val == root.val for child in (root.left, root.right))
