def rack_span(root):
    row = [(root, 0)] if root else []
    widest = 0
    while row:
        widest = max(widest, row[-1][1] - row[0][1] + 1)
        row = [(child, 2 * slot + side) for node, slot in row
               for side, child in enumerate((node.left, node.right)) if child]
    return widest
