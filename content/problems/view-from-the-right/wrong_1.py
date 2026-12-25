def view_from_the_right(root):
    view = []
    row = [root] if root else []
    while row:
        view.append(row[-1].val)
        row = [node.right for node in row if node.right]
    return view
