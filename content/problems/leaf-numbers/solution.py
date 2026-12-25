def leaf_numbers(root):
    def add(node, number):
        if not node:
            return 0
        number = number * 10 + node.val
        if not node.left and not node.right:
            return number
        return add(node.left, number) + add(node.right, number)

    return add(root, 0)
