def one_colour_christmas_tree(root):
    def same(node):
        return not node or node.val == root.val and same(node.left) and same(node.right)
    return same(root)
