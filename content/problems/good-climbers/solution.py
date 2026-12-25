def good_climbers(root):
    def count(node, highest):
        if not node:
            return 0
        highest = max(highest, node.val)
        return (node.val == highest) + count(node.left, highest) + count(node.right, highest)

    return count(root, -inf)
