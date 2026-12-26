def scenery_workshop(hours, before):
    after = [[] for _ in hours]
    need = [0]*len(hours)
    finish = hours[:]
    for a,b in before:
        after[a].append(b)
        need[b] += 1
    queue = deque(i for i in range(len(hours)) if not need[i])
    while queue:
        a = queue.popleft()
        for b in after[a]:
            finish[b] = max(finish[b],finish[a]+hours[b])
            need[b] -= 1
            if not need[b]:
                queue.append(b)
    return max(finish,default=0)
