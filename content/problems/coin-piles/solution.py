def coin_piles(piles):
    # Each move takes 3 coins, and never more than double from one side.
    return [(a + b) % 3 == 0 and a <= 2 * b and b <= 2 * a for a, b in piles]
