def shared_junction(root, first, second):
    def locate(node):
        if not node or node.val in (first, second):
            return node
        left, right = locate(node.left), locate(node.right)
        if left and right:
            return left
        return left or right
    return locate(root).val
