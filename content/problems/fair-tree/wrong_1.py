def fair_tree(numbers):
    def build(low, high):
        if low > high:
            return None
        middle = (low + high + 1) // 2
        return TreeNode(numbers[middle], build(low, middle - 1), build(middle + 1, high))

    return build(0, len(numbers) - 1)
