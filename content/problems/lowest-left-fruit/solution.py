def lowest_left_fruit(root):
    queue = deque([root])
    while queue:
        node = queue.popleft()
        # Right before left: then the last node is the lowest one on the left.
        if node.right:
            queue.append(node.right)
        if node.left:
            queue.append(node.left)
    return node.val
