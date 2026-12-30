def meet_below_the_deepest(root):
    def look(node):
        # Returns the depth below this node and the answer for this part.
        if not node:
            return 0, None
        left, a = look(node.left)
        right, b = look(node.right)
        if left == right:
            return left + 1, a or node
        return (left + 1, a) if left > right else (right + 1, b)
    return look(root)[1]
