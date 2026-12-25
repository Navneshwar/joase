def mirror_the_tree(root):
    if root:
        root.left, root.right = root.right, root.left
    return root
