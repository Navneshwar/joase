def stacked_cans_tree(root):
    queue = deque([root])
    gap = False
    while queue:
        node = queue.popleft()
        if not node:
            gap = True
            continue
        # A can after a gap means that something is missing before it.
        if gap:
            return False
        queue.append(node.left)
        queue.append(node.right)
    return True
