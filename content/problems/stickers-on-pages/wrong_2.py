def stickers_on_pages(stickers, m, n):
    if len(stickers) != m * n:
        return []
    return [stickers[i::m] for i in range(m)]
