def cheer_before_it_fades(joy, k):
    total = 0
    for turn, value in enumerate(sorted(joy)[:k]):
        # In turn 0 nothing is lost yet.
        total += max(0, value - turn)
    return total
