def harvest_rest(root):
    def gains(node):
        if not node:
            return 0, 0
        left_pick, left_rest = gains(node.left)
        right_pick, right_rest = gains(node.right)
        return (node.val + left_pick + right_pick,
                max(left_pick, left_rest) + max(right_pick, right_rest))
    return max(gains(root))
