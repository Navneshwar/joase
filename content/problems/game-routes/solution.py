def game_routes(n, teleports):
    near = [[] for _ in range(n + 1)]
    waiting = [0] * (n + 1)
    for a, b in teleports:
        near[a].append(b)
        waiting[b] += 1
    ways = [0] * (n + 1)
    ways[1] = 1
    ready = [level for level in range(1, n + 1) if waiting[level] == 0]
    while ready:
        level = ready.pop()
        for other in near[level]:
            ways[other] = (ways[other] + ways[level]) % (10**9 + 7)
            waiting[other] -= 1
            # All ways into this level are known now.
            if waiting[other] == 0:
                ready.append(other)
    return ways[n]
