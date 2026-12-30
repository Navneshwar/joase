def orchard_two_trees(root, k):
    seen = set()
    def visit(node):
        if not node:
            return False
        seen.add(node.val)
        if k - node.val in seen:
            return True
        return visit(node.left) or visit(node.right)
    return visit(root)
