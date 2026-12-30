def stacked_cans_tree(root):
    def depth(node):
        return 1 + max(depth(node.left), depth(node.right)) if node else 0
    def fine(node):
        return not node or 0 <= depth(node.left) - depth(node.right) <= 1 and fine(node.left) and fine(node.right)
    return fine(root)
