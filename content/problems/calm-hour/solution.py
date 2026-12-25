def calm_hour(guests, angry, k):
    happy = sum(g for g, a in zip(guests, angry) if not a)
    saved = best = 0
    for i, (g, a) in enumerate(zip(guests, angry)):
        saved += g * a
        if i >= k:
            saved -= guests[i - k] * angry[i - k]
        best = max(best, saved)
    return happy + best
