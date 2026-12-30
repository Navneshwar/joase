def lamp_post_gap(n):
    longest = 0
    last = None
    place = 0
    while n:
        if n & 1:
            if last is not None:
                longest = max(longest, place - last)
            last = last or place
        n >>= 1
        place += 1
    return longest
