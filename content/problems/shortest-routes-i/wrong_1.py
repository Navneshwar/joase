def shortest_routes_i(n, roads):
    near = [[] for _ in range(n + 1)]
    for a, b, length in roads:
        near[a].append((b, length))
        near[b].append((a, length))
    best = [inf] * (n + 1)
    best[1] = 0
    heap = [(0, 1)]
    while heap:
        distance, city = heappop(heap)
        # An older, longer way to this city.
        if distance > best[city]:
            continue
        for other, length in near[city]:
            if distance + length < best[other]:
                best[other] = distance + length
                heappush(heap, (best[other], other))
    return best[1:]
