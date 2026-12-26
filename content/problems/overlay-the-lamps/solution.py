def overlay_the_lamps(first, second):
    if not first or not second:
        return first or second
    merged = TreeNode(first.val + second.val)
    merged.left = overlay_the_lamps(first.left, second.left)
    merged.right = overlay_the_lamps(first.right, second.right)
    return merged
