def irreplaceable_footpaths(n, paths):
    graph = [[] for _ in range(n)]
    for a,b in paths:
        graph[a].append(b)
        graph[b].append(a)
    entered = [-1]*n
    low = [0]*n
    entered[0] = 0
    tick = 0
    bridges = []
    stack = [(0,-1,iter(graph[0]))]
    while stack:
        a,parent,edges = stack[-1]
        b = next(edges,None)
        if b is None:
            stack.pop()
            if parent != -1:
                # No edge from this subtree reaches the parent or an ancestor.
                if low[a] >= entered[parent]:
                    bridges.append(sorted([parent,a]))
                low[parent] = min(low[parent],low[a])
        elif entered[b] == -1:
            tick += 1
            low[b] = entered[b] = tick
            stack.append((b,a,iter(graph[b])))
        elif b != parent:
            low[a] = min(low[a],entered[b])
    return bridges
