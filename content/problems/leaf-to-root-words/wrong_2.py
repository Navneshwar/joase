def leaf_to_root_words(root):
    if not root:
        return ""
    sides = [leaf_to_root_words(c) for c in (root.left, root.right) if c]
    return (min(sides) if sides else "") + chr(97 + root.val)
