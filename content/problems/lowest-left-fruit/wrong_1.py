def lowest_left_fruit(root):
    while root.left or root.right:
        root = root.left or root.right
    return root.val
