def few_stops(n, flights, start, goal, k):
    price = [inf] * n
    price[start] = 0
    for _ in range(k + 1):
        # Read from a copy, or one round could use two flights in a row.
        before = price[:]
        for a, b, cost in flights:
            price[b] = min(price[b], before[a] + cost)
    return price[goal] if price[goal] < inf else -1
