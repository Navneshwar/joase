def author_score(quotes):
    size = len(quotes)
    # More quotes than articles make no difference.
    amount = [0] * (size + 1)
    for quote in quotes:
        amount[min(quote, size)] += 1
    articles = 0
    for h in range(size, -1, -1):
        articles += amount[h]
        if articles >= h:
            return h
