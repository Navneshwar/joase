def shortest_routes_ii(n, roads, queries):
    best = [[inf] * (n + 1) for _ in range(n + 1)]
    for city in range(1, n + 1):
        best[city][city] = 0
    for a, b, length in roads:
        best[a][b] = best[b][a] = min(best[a][b], length)
    # Allow one more city as a stop each time.
    for stop in range(1, n + 1):
        for a in range(1, n + 1):
            for b in range(1, n + 1):
                if best[a][stop] + best[stop][b] < best[a][b]:
                    best[a][b] = best[a][stop] + best[stop][b]
    return [best[a][b] if best[a][b] < inf else -1 for a, b in queries]
