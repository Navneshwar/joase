def balanced_mobile(root):
    def floors(node):
        # -1 means: something below is already out of balance.
        if not node:
            return 0
        left, right = floors(node.left), floors(node.right)
        if abs(left - right) > 1:
            return -1
        return 1 + max(left, right)

    return floors(root) >= 0
