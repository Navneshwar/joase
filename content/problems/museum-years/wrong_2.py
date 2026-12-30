def museum_years(root, low, high):
    if not root:
        return 0
    if root.val < low:
        # Everything on the left is even smaller.
        return museum_years(root.right, low, high)
    if root.val >= high:
        return museum_years(root.left, low, high)
    return 1 + museum_years(root.left, low, high) + museum_years(root.right, low, high)
