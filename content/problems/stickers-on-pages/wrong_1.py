def stickers_on_pages(stickers, m, n):
    return [stickers[i * n:(i + 1) * n] for i in range(m)]
