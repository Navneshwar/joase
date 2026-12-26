def one_crate_per_stop(root):
    moves = 0
    def balance(node):
        nonlocal moves
        if not node:
            return 0
        left, right = balance(node.left), balance(node.right)
        moves += abs(left) + abs(right)
        return node.val - 1 + left + right
    balance(root)
    return moves
