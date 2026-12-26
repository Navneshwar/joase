def no_equal_crowds(text):
    removed = 0
    allowed = inf
    for count in sorted(Counter(text).values(), reverse=True):
        # The next letter must appear less often than the one before it.
        keep = max(0, min(count, allowed))
        removed += count - keep
        allowed = count - 1
    return removed
