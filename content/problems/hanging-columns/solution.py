def hanging_columns(root):
    columns = defaultdict(list)
    row = [(root, 0)] if root else []
    while row:
        ties = defaultdict(list)
        following = []
        for node, col in row:
            ties[col].append(node.val)
            if node.left:
                following.append((node.left, col-1))
            if node.right:
                following.append((node.right, col+1))
        for col, values in ties.items():
            columns[col].extend(sorted(values))
        row = following
    return [columns[col] for col in sorted(columns)]
