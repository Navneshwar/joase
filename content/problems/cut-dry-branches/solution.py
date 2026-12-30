def cut_dry_branches(root):
    if not root:
        return None
    # Clean below first, so that we know what is left.
    root.left = cut_dry_branches(root.left)
    root.right = cut_dry_branches(root.right)
    if root.val == 0 and not root.left and not root.right:
        return None
    return root
