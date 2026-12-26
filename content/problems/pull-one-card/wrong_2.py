def pull_one_card(cards):
    start = zeros = best = 0
    for end, card in enumerate(cards):
        zeros += card == 0
        while zeros > 0:
            zeros -= cards[start] == 0
            start += 1
        # One card of the window is taken out, even if all are 1.
        best = max(best, end - start)
    return best
