def bell_relays(n, wires, start):
    outgoing = [[] for _ in range(n)]
    for a, b, t in wires:
        outgoing[a].append((b, t))
    queue = [(0, start)]
    heard = {}
    while queue:
        time, a = heappop(queue)
        if a in heard:
            continue
        heard[a] = time
        for b, t in outgoing[a]:
            if b not in heard:
                heappush(queue, (time + t, b))
    return max(heard.values()) if len(heard) == n else -1
