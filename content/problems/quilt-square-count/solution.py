def quilt_square_count(cloth):
    above = [0] * (len(cloth[0]) + 1)
    count = 0
    for row in cloth:
        diagonal = 0
        for col, blue in enumerate(row, 1):
            old = above[col]
            # Each smaller side also gives a square ending here.
            above[col] = 1 + min(diagonal, old, above[col - 1]) if blue else 0
            count += above[col]
            diagonal = old
    return count
