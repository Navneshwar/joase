def kiln_checklist(n, before):
    after = [[] for _ in range(n)]
    need = [0] * n
    for a, b in before:
        after[a].append(b)
        need[b] += 1
    ready = [i for i in range(n) if need[i] == 0]
    order = []
    while ready:
        a = heappop(ready)
        order.append(a)
        for b in after[a]:
            need[b] -= 1
            if need[b] == 0:
                heappush(ready, b)
    return order if len(order) == n else []
