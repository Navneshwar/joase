def tree_diameter(n, edges):
    near = [[] for _ in range(n + 1)]
    for a, b in edges:
        near[a].append(b)
        near[b].append(a)

    def farthest(start):
        distance = {start: 0}
        order = [start]
        for node in order:
            for other in near[node]:
                if other not in distance:
                    distance[other] = distance[node] + 1
                    order.append(other)
        return order[-1], distance[order[-1]]

    # The node farthest from anywhere is one end of a longest path.
    end, _ = farthest(1)
    return farthest(end)[1]
