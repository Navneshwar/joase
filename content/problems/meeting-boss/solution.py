def meeting_boss(root, a, b):
    while True:
        if a < root.val and b < root.val:
            root = root.left
        elif a > root.val and b > root.val:
            root = root.right
        else:
            # The two ways part here.
            return root.val
