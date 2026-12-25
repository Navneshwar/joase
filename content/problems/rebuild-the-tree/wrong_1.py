def rebuild_the_tree(top_down, left_right):
    place = {value: i for i, value in enumerate(left_right)}
    values = iter(top_down)

    def build(low, high):
        if low > high:
            return None
        # The next value from the first list is the root of this part.
        node = TreeNode(next(values))
        middle = place[node.val]
        node.right = build(middle + 1, high)
        node.left = build(low, middle - 1)
        return node

    return build(0, len(left_right) - 1)
