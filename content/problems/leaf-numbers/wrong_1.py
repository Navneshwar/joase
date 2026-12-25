def leaf_numbers(root):
    def add(node, number):
        if not node:
            return 0
        number = number * 10 + node.val
        return number + add(node.left, number) + add(node.right, number)

    return add(root, 0)
