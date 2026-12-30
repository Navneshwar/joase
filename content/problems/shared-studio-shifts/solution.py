def shared_studio_shifts(n, conflicts):
    neighbors = [[] for _ in range(n + 1)]
    for a, b in conflicts:
        neighbors[a].append(b)
        neighbors[b].append(a)
    shift = {}
    for start in range(1, n + 1):
        if start in shift:
            continue
        shift[start] = 0
        queue = collections.deque([start])
        while queue:
            member = queue.popleft()
            for other in neighbors[member]:
                if other not in shift:
                    shift[other] = 1 - shift[member]
                    queue.append(other)
                elif shift[other] == shift[member]:
                    return False
    return True
