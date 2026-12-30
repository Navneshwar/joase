def cut_one_tree_branch(root):
    sums = []
    def add(node):
        if not node:
            return 0
        total = node.val + max(add(node.left), add(node.right))
        sums.append(total)
        return total
    whole = add(root)
    # Each node with everything below it can be one of the two trees.
    return max(part * (whole - part) for part in sums) % 1000000007
