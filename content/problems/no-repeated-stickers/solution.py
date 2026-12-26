def no_repeated_stickers(strip):
    last = {}
    start = best = 0
    for i, sticker in enumerate(strip):
        # Start after the earlier copy, but never move back.
        if last.get(sticker, -1) >= start:
            start = last[sticker] + 1
        last[sticker] = i
        best = max(best, i - start + 1)
    return best
