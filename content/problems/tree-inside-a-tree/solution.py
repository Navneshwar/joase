def tree_inside_a_tree(big, small):
    def same(a, b):
        if not a or not b:
            return a is b
        return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

    if not big:
        return False
    return same(big, small) or tree_inside_a_tree(big.left, small) or tree_inside_a_tree(big.right, small)
