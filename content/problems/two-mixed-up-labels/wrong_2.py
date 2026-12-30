def two_mixed_up_labels(root):
    first = second = before = None
    def visit(node):
        nonlocal first, second, before
        if node:
            visit(node.left)
            if before and before.val > node.val:
                # The first fall shows the large number, the last fall the small one.
                first = first or before
                second = second or node
            before = node
            visit(node.right)
    visit(root)
    first.val, second.val = second.val, first.val
    return root
