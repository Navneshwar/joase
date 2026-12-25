def book_shop(prices, pages, x):
    best = [0] * (x + 1)
    for price, count in zip(prices, pages):
        # Go down, so this book is bought at most once.
        for money in range(x, price - 1, -1):
            best[money] = max(best[money], best[money - price] + count)
    return best[x]
