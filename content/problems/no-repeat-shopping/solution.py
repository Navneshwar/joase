def no_repeat_shopping(cards):
    seen = set()
    total = best = start = 0
    for value in cards:
        # Drop cards at the front until the new value is unique.
        while value in seen:
            seen.remove(cards[start])
            total -= cards[start]
            start += 1
        seen.add(value)
        total += value
        best = max(best, total)
    return best
