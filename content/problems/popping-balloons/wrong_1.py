def popping_balloons(balloons):
    row = [1, *balloons, 1]
    n = len(row)
    # best[a][b]: most points from popping everything strictly between a and b.
    best = [[0] * n for _ in range(n)]
    for width in range(2, n):
        for a in range(n - width):
            b = a + width
            best[a][b] = max(best[a][last] + row[last - 1] * row[last] * row[last + 1] + best[last][b] for last in range(a + 1, b))
    return best[0][n - 1]
