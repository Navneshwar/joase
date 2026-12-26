def balcony_readings(root):
    row = [root] if root else []
    means = []
    while row:
        means.append(round(sum(n.val for n in row) / len(row), 2))
        row = [c for n in row for c in (n.left, n.right) if c]
    return means
