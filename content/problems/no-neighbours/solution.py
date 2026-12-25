def no_neighbours(apples):
    skipped = taken = 0
    for count in apples:
        # Taking this tree means that the one before was skipped.
        skipped, taken = max(skipped, taken), skipped + count
    return max(skipped, taken)
