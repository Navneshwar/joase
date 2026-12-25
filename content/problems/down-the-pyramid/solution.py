def down_the_pyramid(rows):
    best = rows[-1][:]
    # From the bottom up, every number knows its cheapest way down.
    for row in reversed(rows[:-1]):
        for i, number in enumerate(row):
            best[i] = number + min(best[i], best[i + 1])
    return best[0]
