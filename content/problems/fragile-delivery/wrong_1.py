def fragile_delivery(n, links, start, finish):
    graph = [[] for _ in range(n)]
    for a,b,p in links:
        graph[a].append((b,p/100))
        graph[b].append((a,p/100))
    best = [0.0]*n
    best[start] = 1.0
    queue = [(-1.0,start)]
    while queue:
        negative,a = heappop(queue)
        chance = -negative
        if a == finish:
            return round(chance,6)
        if chance < best[a]:
            continue
        for b,factor in graph[a]:
            value = min(chance,factor)
            if value > best[b]:
                best[b] = value
                heappush(queue,(-value,b))
    return 0.0
