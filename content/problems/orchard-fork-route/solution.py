def orchard_fork_route(root, start, finish):
    parent = {root.val: (None, "")}
    pending = [root]
    while pending:
        node = pending.pop()
        for child, step in ((node.left, "L"), (node.right, "R")):
            if child:
                parent[child.val] = (node.val, step)
                pending.append(child)

    def root_path(value):
        path = []
        while value != root.val:
            value, step = parent[value]
            path.append(step)
        return path[::-1]

    source = root_path(start)
    target = root_path(finish)
    shared = 0
    while shared < min(len(source), len(target)) and source[shared] == target[shared]:
        shared += 1
    return "U" * (len(source) - shared) + "".join(target[shared:])
