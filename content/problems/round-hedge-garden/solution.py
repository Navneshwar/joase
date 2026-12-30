def round_hedge_garden(trees, x, t):
    trees = trees[:]
    n = len(trees)
    start = 0
    for _ in range(t):
        planned = {(start + i) % n for i in range(x)}
        for i in range(n):
            if i in planned and trees[i] > 1:
                trees[i] -= 1
            else:
                trees[i] += 1
        # Tomorrow the gardener goes on here.
        start = (start + x) % n
    return trees
