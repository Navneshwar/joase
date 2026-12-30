def two_songs_one_tape(a, b):
    n, m = len(a), len(b)
    # size[i][j] is the length of the shortest text for a[i:] and b[j:].
    size = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n or j == m:
                size[i][j] = n - i + m - j
            elif a[i] == b[j]:
                size[i][j] = 1 + size[i + 1][j + 1]
            else:
                size[i][j] = 1 + min(size[i + 1][j], size[i][j + 1])
    text, i, j = "", 0, 0
    while i < n and j < m:
        if a[i] == b[j]:
            text, i, j = text + a[i], i + 1, j + 1
        # Both choices can be equally short. Then the smaller letter wins.
        elif (size[i + 1][j], a[i]) < (size[i][j + 1], b[j]):
            text, i = text + a[i], i + 1
        else:
            text, j = text + b[j], j + 1
    return text + a[i:] + b[j:]
