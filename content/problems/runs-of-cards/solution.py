def runs_of_cards(cards, size):
    left = Counter(cards)
    for card in sorted(left):
        need = left[card]
        # The lowest card can only be the start of a group.
        for other in range(card, card + size) if need else ():
            if left[other] < need:
                return False
            left[other] -= need
    return True
