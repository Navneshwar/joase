def tree_distances_ii(n, edges):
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
    size = [1] * (n + 1)
    for node in reversed(order):
        size[parent[node]] += size[node]
    answer = [0] * (n + 1)
    # Each node is counted once by every group above it.
    answer[1] = sum(size[node] for node in order[1:])
    for node in order[1:]:
        answer[node] = answer[parent[node]] + n - 2 * size[node]
    return answer[1:]
