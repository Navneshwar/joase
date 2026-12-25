def floor_by_floor(root):
    floors = []
    row = [root] if root else []
    while row:
        floors.append([node.val for node in row])
        row = [child for node in row for child in (node.left, node.right) if child]
    return floors
