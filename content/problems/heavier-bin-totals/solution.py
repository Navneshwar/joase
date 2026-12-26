def heavier_bin_totals(root):
    total = 0
    def visit(node):
        nonlocal total
        if node:
            visit(node.right)
            total += node.val
            node.val = total
            visit(node.left)
    visit(root)
    return root
