def crossed_ribbons(gift):
    n = len(gift)
    total = sum(gift[i][i] + gift[i][n - 1 - i] for i in range(n))
    # With an odd size, the middle was added twice.
    return total
