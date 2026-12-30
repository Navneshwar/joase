def comb_the_tree_straight(root):
    start = end = TreeNode(0)
    def visit(node):
        nonlocal end
        if node:
            visit(node.left)
            # Cut the old left link and hang the node on the line.
            node.left = None
            end.right = node
            end = node
            visit(node.right)
    visit(root)
    return start.right
