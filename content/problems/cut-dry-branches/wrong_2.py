def cut_dry_branches(root):
    if not root or root.val == 0 and not root.left and not root.right:
        return None
    root.left = cut_dry_branches(root.left)
    root.right = cut_dry_branches(root.right)
    return root
