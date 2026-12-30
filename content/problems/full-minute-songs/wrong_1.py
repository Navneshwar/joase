def full_minute_songs(seconds):
    count = [0] * 60
    pairs = 0
    for length in seconds:
        rest = length % 60
        # The second % 60 turns 60 into 0 when the rest is 0.
        pairs += (count[60 - rest] if rest else 0)
        count[rest] += 1
    return pairs
