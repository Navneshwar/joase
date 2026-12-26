def stall_upgrades(jobs, funds, limit):
    waiting = sorted(jobs)
    ready = []
    i = 0
    for _ in range(limit):
        while i < len(waiting) and waiting[i][0] <= funds:
            heapq.heappush(ready,-waiting[i][1])
            i += 1
        if not ready:
            break
        funds -= heapq.heappop(ready)
    return funds
