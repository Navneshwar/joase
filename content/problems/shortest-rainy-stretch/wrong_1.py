def shortest_rainy_stretch(rain, x):
    shortest = inf
    total = start = 0
    for end, amount in enumerate(rain):
        total += amount
        # Drop days at the front as long as the rest is still enough.
        while total >= x:
            shortest = min(shortest, end - start + 1)
            total -= rain[start]
            start += 1
    return shortest if shortest < inf else 0
