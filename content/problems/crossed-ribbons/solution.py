def crossed_ribbons(gift):
    n = len(gift)
    total = sum(gift[i][i] + gift[i][n - 1 - i] for i in range(n))
    # With an odd size, the middle was added twice.
    if n % 2:
        total -= gift[n // 2][n // 2]
    return total
