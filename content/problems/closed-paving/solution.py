def closed_paving(yard):
    if not yard:
        return 0
    ways = [0] * len(yard[0])
    ways[0] = 1
    for row in yard:
        for j, closed in enumerate(row):
            if closed:
                ways[j] = 0
            elif j:
                ways[j] += ways[j-1]
    return ways[-1]
