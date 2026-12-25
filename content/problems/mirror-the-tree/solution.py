def mirror_the_tree(root):
    if root:
        root.left, root.right = mirror_the_tree(root.right), mirror_the_tree(root.left)
    return root
