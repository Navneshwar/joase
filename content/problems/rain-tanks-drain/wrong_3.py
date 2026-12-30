def rain_tanks_drain(water, m, k, t):
    result = []
    for litres in water:
        for _ in range(t - 1):
            litres += 1
            if litres == m:
                litres -= k
        result.append(litres)
    return result
