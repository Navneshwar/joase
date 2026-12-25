def rectangle_cutting(a, b):
    cuts = [[0] * (b + 1) for _ in range(a + 1)]
    for h in range(1, a + 1):
        for w in range(1, b + 1):
            if h != w:
                across = [cuts[i][w] + cuts[h - i][w] + 1 for i in range(1, h // 2 + 1)]
                down = [cuts[h][i] + cuts[h][w - i] + 1 for i in range(1, w // 2 + 1)]
                cuts[h][w] = min(across + down)
    return cuts[a][b]
