def cabinet_walk(root):
    labels = []
    stack = []
    node = root
    while node or stack:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        labels.append(node.val)
        node = node.right
    return labels
