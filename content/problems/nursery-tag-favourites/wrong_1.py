def nursery_tag_favourites(root):
    stack = []
    node = root
    previous = None
    run = best = 0
    modes = []
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        # In sorted order, equal tags form one uninterrupted run.
        run = run + 1 if node.val == previous else 1
        if run > best:
            best = run
            modes.append(node.val)
        elif run == best:
            modes.append(node.val)
        previous = node.val
        node = node.right
    return modes
