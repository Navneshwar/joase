def tree_matching(n, edges):
    near = [[] for _ in range(n + 1)]
    for a, b in edges:
        near[a].append(b)
        near[b].append(a)
    order, parent = [1], [0] * (n + 1)
    for node in order:
        for other in near[node]:
            if other != parent[node]:
                parent[other] = node
                order.append(other)
    taken = [False] * (n + 1)
    taken[0] = True
    pairs = 0
    for node in reversed(order):
        # A leaf can only pair with its parent.
        if not taken[node] and not taken[parent[node]]:
            taken[node] = taken[parent[node]] = True
            pairs += 1
    return pairs
