def junction_ring(root, start, steps):
    parents = {root: None}
    queue = [root]
    for node in queue:
        if node.val == start:
            origin = node
        for child in (node.left, node.right):
            if child:
                parents[child] = node
                queue.append(child)
    frontier = [origin]
    seen = {origin}
    for distance in range(steps):
        following = []
        for node in frontier:
            for other in (node.left, node.right, parents[node]):
                if other and other not in seen:
                    following.append(other)
                    seen.add(other)
        frontier = following
        if not frontier:
            break
    return sorted(n.val for n in frontier)
