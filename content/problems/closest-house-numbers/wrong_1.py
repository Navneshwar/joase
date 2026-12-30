def closest_house_numbers(root):
    best = inf
    stack = [root]
    while stack:
        node = stack.pop()
        for child in (node.left, node.right):
            if child:
                best = min(best, abs(node.val - child.val))
                stack.append(child)
    return best
