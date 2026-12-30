def two_letter_dominoes(dominoes):
    waiting = Counter()
    length = 0
    for domino in dominoes:
        partner = domino[::-1]
        if waiting[partner]:
            waiting[partner] -= 1
            length += 4
        else:
            waiting[domino] += 1
    # One domino like "gg" without a partner can stand in the middle.
    if any(n and d[0] == d[1] for d, n in waiting.items()):
        length += 2 * sum(n for d, n in waiting.items() if d[0] == d[1])
    return length
