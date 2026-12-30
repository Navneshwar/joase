def pattern_of_ten_repeats(pattern):
    seen, repeated = set(), set()
    for i in range(0, len(pattern) - 9, 10):
        piece = pattern[i:i + 10]
        if piece in seen:
            repeated.add(piece)
        seen.add(piece)
    return sorted(repeated)
