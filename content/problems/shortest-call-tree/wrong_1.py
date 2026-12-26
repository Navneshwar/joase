def shortest_call_tree(n, lines):
    if n == 1:
        return [0]
    graph = [set() for _ in range(n)]
    for a,b in lines:
        graph[a].add(b)
        graph[b].add(a)
    leaves = [i for i in range(n) if len(graph[i]) == 1]
    left = n
    # Peel whole layers so the center stays in place.
    while left > 2:
        left -= len(leaves)
        fresh = []
        for a in leaves:
            b = graph[a].pop()
            graph[b].remove(a)
            if len(graph[b]) == 1:
                fresh.append(b)
        leaves = fresh
    return sorted(leaves)[:1]
