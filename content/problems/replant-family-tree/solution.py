def replant_family_tree(readings):
    i = 0
    def build(limit):
        nonlocal i
        # A value above the limit belongs further up.
        if i == len(readings) or readings[i] > limit:
            return None
        node = TreeNode(readings[i])
        i += 1
        node.left = build(node.val)
        node.right = build(limit)
        return node
    return build(inf)
