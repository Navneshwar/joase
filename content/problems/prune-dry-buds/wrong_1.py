def prune_dry_buds(root, target):
    # Revisit each node after both of its children have been pruned.
    pending = [(root, None, False)]
    while pending:
        node, parent, visited = pending.pop()
        if not visited:
            pending.append((node, parent, True))
            for child in (node.left, node.right):
                if child:
                    pending.append((child, node, False))
        elif node.val == target and (not node.left or not node.right):
            if parent is None:
                return None
            if parent.left is node:
                parent.left = None
            else:
                parent.right = None
    return root
