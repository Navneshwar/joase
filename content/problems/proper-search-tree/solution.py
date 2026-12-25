def proper_search_tree(root):
    def fits(node, low, high):
        if not node:
            return True
        if not low < node.val < high:
            return False
        return fits(node.left, low, node.val) and fits(node.right, node.val, high)

    return fits(root, -inf, inf)
