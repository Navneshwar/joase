def left_pan_weights(root):
    def weigh(node, on_left):
        if not node:
            return 0
        if not node.left and not node.right:
            return node.val if on_left else 0
        return weigh(node.left, True) + weigh(node.right, False)
    return weigh(root, False)
