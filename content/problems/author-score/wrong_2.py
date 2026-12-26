def author_score(quotes):
    return sum(quotes) // len(quotes) if quotes else 0
