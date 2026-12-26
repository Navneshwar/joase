def fairground_hops(track):
    end = len(track)-1
    queue = deque([(0,0)])
    seen = {0}
    while queue:
        a, turns = queue.popleft()
        if a == end:
            return turns
        for landing in range(a+1,min(end,a+5)+1):
            b = landing if track[landing] == -1 else track[landing]
            if b not in seen:
                seen.add(b)
                queue.append((b,turns+1))
    return -1
