def same_colour_tree_walk(root):
    longest = 0
    def down(node):
        # The longest walk of equal numbers that goes down from this node.
        nonlocal longest
        if not node:
            return 0
        left, right = down(node.left), down(node.right)
        left = left + 1 if node.left and node.left.val == node.val else 0
        right = right + 1 if node.right and node.right.val == node.val else 0
        # At this node the walk may bend.
        longest = max(longest, left + right)
        return max(left, right)
    down(root)
    return longest
