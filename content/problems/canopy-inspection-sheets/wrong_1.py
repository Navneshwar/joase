def canopy_inspection_sheets(root):
    rows = []
    layer = [root] if root else []
    while layer:
        rows.append([node.val for node in layer])
        layer = [child for node in layer for child in (node.left, node.right) if child]
    # keep discovery order
    return rows
