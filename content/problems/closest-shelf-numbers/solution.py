def closest_shelf_numbers(root):
    best, before = inf, None
    waiting, node = [], root
    while waiting or node:
        while node:
            waiting.append(node)
            node = node.left
        node = waiting.pop()
        # In sorted order, the closest pair stands side by side.
        if before is not None:
            best = min(best, node.val - before)
        before = node.val
        node = node.right
    return best
