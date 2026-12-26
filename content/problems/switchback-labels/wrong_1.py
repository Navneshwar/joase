def switchback_labels(root):
    rows = []
    line = [root] if root else []
    while line:
        labels = [node.val for node in line]
        rows.append(labels[::-1] if len(rows) % 2 == 0 else labels)
        line = [child for node in line for child in (node.left, node.right) if child]
    return rows
