def closest_house_numbers(root):
    smallest, before = inf, None
    def visit(node):
        nonlocal smallest, before
        if node:
            visit(node.left)
            # In sorted order, the closest value is the one just before.
            if before is not None:
                smallest = min(smallest, node.val - before)
            before = node.val
            visit(node.right)
    visit(root)
    return smallest
