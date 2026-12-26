def fork_itineraries(root):
    result, path = [], []
    def walk(node):
        if node:
            path.append(node.val)
            if not node.left and not node.right:
                result.append(path.copy())
            walk(node.left)
            walk(node.right)
            path.pop()
    walk(root)
    return result
