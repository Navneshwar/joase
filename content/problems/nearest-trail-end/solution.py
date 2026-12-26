def nearest_trail_end(root):
    if not root:
        return 0
    queue = deque([(root, 1)])
    while queue:
        node, stops = queue.popleft()
        if not node.left and not node.right:
            return stops
        for child in (node.left, node.right):
            if child:
                queue.append((child, stops + 1))
