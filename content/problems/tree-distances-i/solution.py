def tree_distances_i(n, edges):
    near = [[] for _ in range(n + 1)]
    for a, b in edges:
        near[a].append(b)
        near[b].append(a)

    def distances(start):
        distance = [-1] * (n + 1)
        distance[start] = 0
        order = [start]
        for node in order:
            for other in near[node]:
                if distance[other] < 0:
                    distance[other] = distance[node] + 1
                    order.append(other)
        return distance, order[-1]

    _, first = distances(1)
    one, second = distances(first)
    two, _ = distances(second)
    # The farthest node is always one end of a longest path.
    return [max(a, b) for a, b in zip(one[1:], two[1:])]
