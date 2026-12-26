def shuttle_changes(loops, start, finish):
    if start == finish:
        return 0
    serving = defaultdict(list)
    for bus,stops in enumerate(loops):
        for stop in stops:
            serving[stop].append(bus)
    queue = deque([(start,0)])
    seen = {start}
    taken = set()
    while queue:
        stop,count = queue.popleft()
        for bus in serving[stop]:
            if bus in taken:
                continue
            taken.add(bus)
            for other in loops[bus]:
                if other == finish:
                    return count+1
                if other not in seen:
                    seen.add(other)
                    queue.append((other,count+1))
    return -1
