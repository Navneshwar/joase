def neighbour_on_the_right(root):
    rows = []
    row = [root] if root else []
    while row:
        values = [node.val for node in row]
        rows.append([[value, after] for value, after in zip(values, values[1:] + [None])])
        row = [child for node in row for child in (node.left, node.right) if child]
    return rows
