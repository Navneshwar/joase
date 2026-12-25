def short_rain(drops, goal):
    left = total = 0
    best = len(drops) + 1
    for right, amount in enumerate(drops):
        total += amount
        # Try every shorter stretch ending at this minute.
        while total >= goal:
            best = min(best, right - left + 1)
            total -= drops[left]
            left += 1
    # A length beyond the log means the gauge never filled.
    return best if best <= len(drops) else 0
