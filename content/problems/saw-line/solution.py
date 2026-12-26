def saw_line(wall):
    gaps = Counter()
    for row in wall:
        edge = 0
        # The outer edge on the right does not count.
        for plank in row[:-1]:
            edge += plank
            gaps[edge] += 1
    return len(wall) - max(gaps.values(), default=0)
