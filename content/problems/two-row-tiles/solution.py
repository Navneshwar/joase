def two_row_tiles(n):
    # full: both rows end evenly. corner: one row is one field longer, two mirrored cases together.
    full_before, full, corner = 0, 1, 0
    for _ in range(n):
        full_before, full, corner = full, (full + full_before + corner) % 1000000007, (corner + 2 * full_before) % 1000000007
    return full
