def high_score(n, tunnels):
    def reach(start, pairs):
        found, todo = {start}, [start]
        near = [[] for _ in range(n + 1)]
        for a, b in pairs:
            near[a].append(b)
        while todo:
            for room in near[todo.pop()]:
                if room not in found:
                    found.add(room)
                    todo.append(room)
        return found

    # Only rooms between the start and the end matter.
    useful = reach(1, [(a, b) for a, b, _ in tunnels]) & reach(n, [(b, a) for a, b, _ in tunnels])
    score = [-inf] * (n + 1)
    score[1] = 0
    for step in range(n):
        changed = False
        for a, b, points in tunnels:
            if a in useful and b in useful and score[a] + points > score[b]:
                score[b] = score[a] + points
                changed = True
        if not changed:
            return score[n]
    return -1
