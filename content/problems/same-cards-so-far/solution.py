def same_cards_so_far(a, b):
    seen = set()
    both = 0
    counts = []
    for x, y in zip(a, b):
        for card in (x, y):
            # The second time a number appears, both players have laid it.
            if card in seen:
                both += 1
            seen.add(card)
        counts.append(both)
    return counts
