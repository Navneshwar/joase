def orchard_two_trees(root, k):
    seen = set()
    def visit(node):
        if not node:
            return False
        if k - node.val in seen:
            return True
        seen.add(node.val)
        return visit(node.left) or visit(node.right)
    return visit(root)
