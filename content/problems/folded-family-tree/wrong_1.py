def folded_family_tree(text):
    parts = iter(text.split(","))

    def build():
        part = next(parts)
        if part == "#":
            return None
        node = TreeNode(int(part))
        # The left side is written completely before the right side begins.
        node.right = build()
        node.left = build()
        return node

    return build()
