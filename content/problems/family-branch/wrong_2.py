def family_branch(root, wanted):
    while root.val != wanted:
        root = root.left if wanted < root.val else root.right
    return root
