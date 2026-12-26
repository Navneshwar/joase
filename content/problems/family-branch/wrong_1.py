def family_branch(root, wanted):
    while root and root.val != wanted:
        # The order tells you which side to drop.
        root = root.right if wanted < root.val else root.left
    return root
