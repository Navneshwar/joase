def butterfly_tree(root):
    def mirrored(a, b):
        if not a or not b:
            return a is b
        return a.val == b.val and mirrored(a.left, b.right) and mirrored(a.right, b.left)

    return not root or mirrored(root.left, root.right)
