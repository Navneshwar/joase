def fewest_pieces(ribbon):
    pieces = 0
    seen = set()
    for letter in ribbon:
        if letter in seen:
            # Cut as late as possible, just before the repeat.
            pieces += 1
            seen = set()
        seen.add(letter)
    return pieces
