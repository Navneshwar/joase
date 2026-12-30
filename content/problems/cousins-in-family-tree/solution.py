def cousins_in_family_tree(root, x, y):
    found = []
    queue = deque([(root, None, 0)])
    while queue:
        node, parent, level = queue.popleft()
        if node.val in (x, y):
            found.append((parent, level))
        for child in (node.left, node.right):
            if child:
                queue.append((child, node.val, level + 1))
    (parent_x, level_x), (parent_y, level_y) = found
    return level_x == level_y and parent_x != parent_y
