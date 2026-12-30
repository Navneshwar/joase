def leaf_to_root_words(root):
    best = None
    def visit(node, below):
        nonlocal best
        if not node:
            return
        # The word is read upwards, so the new letter goes in front.
        word = chr(97 + node.val) + below
        if not node.left and not node.right and (best is None or word < best):
            best = word
        visit(node.left, word)
        visit(node.right, word)
    visit(root, "")
    return best
