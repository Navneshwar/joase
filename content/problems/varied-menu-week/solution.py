def varied_menu_week(points, k):
    count = defaultdict(int)
    total = best = 0
    for i, value in enumerate(points):
        count[value] += 1
        total += value
        if i >= k:
            old = points[i - k]
            count[old] -= 1
            total -= old
            if count[old] == 0:
                del count[old]
        # k different meals in the window mean no repeat.
        if len(count) == k:
            best = max(best, total)
    return best
