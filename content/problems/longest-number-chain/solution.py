def longest_number_chain(numbers):
    cards = set(numbers)
    best = 0
    for card in cards:
        # Count only from the lowest card of a chain.
        if card - 1 not in cards:
            end = card
            while end + 1 in cards:
                end += 1
            best = max(best, end - card + 1)
    return best
