def band_inventory(root, low, high):
    if not root:
        return 0
    if root.val < low:
        return band_inventory(root.right, low, high)
    if root.val >= high:
        return band_inventory(root.left, low, high)
    return root.val + band_inventory(root.left, low, high) + band_inventory(root.right, low, high)
