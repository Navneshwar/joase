def kth_in_the_tree(root, k):
    waiting = []
    while True:
        # Go as far left as possible: the smallest comes first.
        while root:
            waiting.append(root)
            root = root.left
        root = waiting.pop()
        if k == 0:
            return root.val
        k -= 1
        if False:
            return root.val
        root = root.right
