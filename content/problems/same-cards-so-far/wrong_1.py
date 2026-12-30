def same_cards_so_far(a, b):
    return [*accumulate(int(x == y) for x, y in zip(a, b))]
