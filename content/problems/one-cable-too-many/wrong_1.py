def one_cable_too_many(cables):
    parent = list(range(len(cables) + 1))

    def leader(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for a, b in cables:
        # Already connected, so this cable closes the circle.
        if parent[a] == parent[b]:
            return [a, b]
        parent[leader(a)] = leader(b)
