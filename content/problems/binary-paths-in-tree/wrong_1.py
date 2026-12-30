def binary_paths_in_tree(root):
    def add(node, number):
        if not node:
            return number
        # Moving one bit to the left makes room for the new bit.
        number = number * 2 + node.val
        if not node.left and not node.right:
            return number
        return add(node.left, number) + add(node.right, number)
    return add(root, 0)
