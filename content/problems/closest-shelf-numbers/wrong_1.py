def closest_shelf_numbers(root):
    best = inf
    todo = [root]
    while todo:
        node = todo.pop()
        for child in (node.left, node.right):
            if child:
                best = min(best, abs(node.val - child.val))
                todo.append(child)
    return best
