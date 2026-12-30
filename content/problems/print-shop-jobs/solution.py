def print_shop_jobs(jobs, needs, stock):
    waiting = collections.defaultdict(list)
    remaining = {}
    for job, items in zip(jobs, needs):
        remaining[job] = len(items)
        for item in items:
            waiting[item].append(job)
    ready = collections.deque(stock)
    finished = []
    while ready:
        item = ready.popleft()
        for job in waiting[item]:
            remaining[job] -= 1
            if remaining[job] == 0:
                finished.append(job)
                ready.append(job)
    return finished
