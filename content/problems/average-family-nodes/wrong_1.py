def average_family_nodes(root):
    found = 0
    def look(node):
        # Returns the sum and the number of nodes of this part.
        nonlocal found
        if not node:
            return 0, 0
        left_sum, left_count = look(node.left)
        right_sum, right_count = look(node.right)
        total = left_sum + node.val + right_sum
        count = left_count + 1 + right_count
        found += node.val == (left_sum + right_sum) // max(1, count - 1)
        return total, count
    look(root)
    return found
