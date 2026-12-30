def pattern_of_ten_repeats(pattern):
    seen, repeated = set(), set()
    for i in range(len(pattern) - 10):
        piece = pattern[i:i + 10]
        if piece in seen:
            repeated.add(piece)
        seen.add(piece)
    return sorted(repeated)
