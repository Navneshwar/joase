def cooling_machines(jobs, pause):
    ready = [-count for count in Counter(jobs).values()]
    heapify(ready)
    cooling = deque()
    minute = 0
    while ready or cooling:
        minute += 1
        if ready:
            # Run the machine with the most jobs left.
            left = heappop(ready) + 1
            if left:
                cooling.append((minute + pause + 1, left))
        if cooling and cooling[0][0] == minute:
            heappush(ready, cooling.popleft()[1])
    return minute
