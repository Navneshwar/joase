def ending_chutes(exits):
    n = len(exits)
    incoming = [[] for _ in exits]
    remaining = list(map(len, exits))
    for a,row in enumerate(exits):
        for b in row:
            incoming[b].append(a)
    queue = deque(i for i in range(n) if not remaining[i])
    while queue:
        b = queue.popleft()
        for a in incoming[b]:
            remaining[a] -= 1
            if remaining[a] == 0:
                queue.append(a)
    return [i for i in range(n) if remaining[i] == 0]
