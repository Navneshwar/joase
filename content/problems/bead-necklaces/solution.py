def bead_necklaces(n, red, blue, green):
    rows = 0
    for r in range(red, n - blue - green + 1):
        for b in range(blue, n - r - green + 1):
            # Choose the places of the red beads, then those of the blue ones.
            rows += math.comb(n, r) * math.comb(n - r, b)
    return rows
