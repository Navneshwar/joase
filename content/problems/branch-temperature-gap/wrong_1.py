def branch_temperature_gap(root):
    def gap(node, low, high):
        if not node:
            return abs(high) - abs(low)
        low, high = min(low, node.val), max(high, node.val)
        return max(gap(node.left, low, high), gap(node.right, low, high))
    return gap(root, root.val, root.val) if root else 0
