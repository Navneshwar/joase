def lantern_relays(lamps):
    n = len(lamps)
    graph = [[] for _ in lamps]
    for i,(x,y,radius) in enumerate(lamps):
        for j,(u,v,_) in enumerate(lamps):
            if i != j and (x-u)**2 + (y-v)**2 <= radius**2:
                graph[i].append(j)
    best = 0
    for i in range(n):
        seen = {i}
        queue = deque([i])
        while queue:
            for j in graph[queue.popleft()]:
                if j not in seen:
                    seen.add(j)
                    queue.append(j)
        best = max(best,len(seen))
        if best == n:
            break
    return best
