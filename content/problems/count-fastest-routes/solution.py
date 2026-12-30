def count_fastest_routes(n, streets):
    near = defaultdict(list)
    for a, b, minutes in streets:
        near[a].append((b, minutes))
        near[b].append((a, minutes))
    best, ways = [0] + [inf] * (n - 1), [1] + [0] * (n - 1)
    heap = [(0, 0)]
    while heap:
        time, a = heappop(heap)
        if time > best[a]:
            continue
        for b, minutes in near[a]:
            if time + minutes < best[b]:
                best[b], ways[b] = time + minutes, ways[a]
                heappush(heap, (best[b], b))
            elif time + minutes == best[b]:
                # Another way that is just as fast.
                ways[b] = (ways[b] + ways[a]) % 1000000007
    return ways[-1]
