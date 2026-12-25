def flight_discount(n, flights):
    near = [[] for _ in range(n + 1)]
    for a, b, price in flights:
        near[a].append((b, price))
    # State 0: coupon unused. State 1: coupon used.
    best = [[inf, inf] for _ in range(n + 1)]
    best[1][0] = 0
    heap = [(0, 1, 0)]
    while heap:
        cost, city, used = heappop(heap)
        if cost > best[city][used]:
            continue
        for other, price in near[city]:
            options = [(cost + price, used)]
            if not used:
                options.append((cost + price // 2, 1))
            for total, state in options:
                if total < best[other][state]:
                    best[other][state] = total
                    heappush(heap, (total, other, state))
    return min(best[n])
