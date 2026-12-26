def engraver_queue(jobs):
    arrivals = sorted((a,d,i) for i,(a,d) in enumerate(jobs))
    ready, order = [], []
    clock = i = 0
    while ready or i<len(arrivals):
        if not ready:
            clock = max(clock,arrivals[i][0])
        while i<len(arrivals) and arrivals[i][0]<=clock:
            arrival,duration,job = arrivals[i]
            heapq.heappush(ready,(duration,-job))
            i += 1
        duration,job = heapq.heappop(ready)
        order.append(job)
        clock += duration
    return order
