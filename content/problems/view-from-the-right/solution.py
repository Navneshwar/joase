def view_from_the_right(root):
    view = []
    row = [root] if root else []
    while row:
        view.append(row[-1].val)
        row = [child for node in row for child in (node.left, node.right) if child]
    return view
