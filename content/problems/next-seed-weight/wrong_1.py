def next_seed_weight(root):
    lightest = root.val
    next_weight = None
    pending = [root]
    while pending:
        node = pending.pop()
        if node.val > lightest:
            # Descendants cannot improve on this branch's minimum.
            if next_weight is None or node.val > next_weight:
                next_weight = node.val
        elif node.left:
            pending.extend([node.left, node.right])
    return -1 if next_weight is None else next_weight
