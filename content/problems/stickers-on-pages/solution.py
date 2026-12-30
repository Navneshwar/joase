def stickers_on_pages(stickers, m, n):
    if len(stickers) != m * n:
        return []
    return [stickers[i * n:(i + 1) * n] for i in range(m)]
