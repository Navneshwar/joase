def savings_ladder_tree(root):
    total = 0
    def visit(node):
        nonlocal total
        if node:
            # Right, node, left: that is from large to small.
            visit(node.right)
            total += node.val
            node.val = total
            visit(node.left)
    visit(root)
    return root
