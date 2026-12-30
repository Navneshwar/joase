def flip_pairs_of_signs(grid):
    values = [value for row in grid for value in row]
    total = sum(abs(value) for value in values)
    negative = sum(value < 0 for value in values)
    # Minus signs can only disappear in pairs. One that is left goes to the smallest number.
    if negative % 2:
        total -= 2 * min(abs(value) for value in values)
    return total
