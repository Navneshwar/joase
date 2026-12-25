def short_rain(drops, goal):
    left = total = 0
    best = len(drops) + 1
    for right, amount in enumerate(drops):
        total += amount
        while total >= goal:
            best = min(best, right - left)
            total -= drops[left]
            left += 1
    return best if best <= len(drops) else 0
