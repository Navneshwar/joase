def richest_floor(root):
    best, answer = -inf, 0
    row, level = [root], 1
    while row:
        total = sum(node.val for node in row)
        # Only a larger sum wins, so the upper level is kept in a tie.
        if total >= best:
            best, answer = total, level
        row = [child for node in row for child in (node.left, node.right) if child]
        level += 1
    return answer
