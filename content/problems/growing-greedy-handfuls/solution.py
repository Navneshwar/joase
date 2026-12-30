def growing_greedy_handfuls(piles):
    # left[i] is the number of coins from pile i to the end.
    left = [*accumulate(piles[::-1])][::-1] + [0]
    @cache
    def best(i, m):
        # The most coins for the player whose turn it is.
        if i + 2 * m >= len(piles):
            return left[i]
        return max(left[i] - best(i + x, max(m, x)) for x in range(1, 2 * m + 1))
    return best(0, 1)
