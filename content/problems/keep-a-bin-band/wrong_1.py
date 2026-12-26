def keep_a_bin_band(root, low, high):
    if not root:
        return None
    if root.val <= low:
        return keep_a_bin_band(root.right, low, high)
    if root.val > high:
        return keep_a_bin_band(root.left, low, high)
    root.left = keep_a_bin_band(root.left, low, high)
    root.right = keep_a_bin_band(root.right, low, high)
    return root
