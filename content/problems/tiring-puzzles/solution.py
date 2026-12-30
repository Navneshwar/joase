def tiring_puzzles(puzzles):
    n = len(puzzles)
    # best[i] is the most points from puzzle i to the end.
    best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        points, rest = puzzles[i]
        after = min(n, i + rest + 1)
        best[i] = max(best[i + 1], points + best[after])
    return best[0]
