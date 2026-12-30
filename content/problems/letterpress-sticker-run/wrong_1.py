def letterpress_sticker_run(sheet):
    stock = collections.Counter(sheet)
    return min(stock["b"], stock["a"], stock["l"], stock["o"] // 2, stock["n"])
