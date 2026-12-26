def arrows_to_depot(n, lanes):
    graph = [[] for _ in range(n)]
    for a,b in lanes:
        graph[a].append((b,1))
        graph[b].append((a,0))
    total = 0
    queue = deque([(0,-1)])
    while queue:
        a,parent = queue.popleft()
        for b,reverse in graph[a]:
            if b != parent:
                total += 1 - reverse
                queue.append((b,a))
    return total
