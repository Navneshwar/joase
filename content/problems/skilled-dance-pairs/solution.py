def skilled_dance_pairs(a, b, k):
    # The weakest of one group needs the strongest of the other.
    weakest_first = sorted(a)
    strongest_first = sorted(b, reverse=True)
    return all(x + y >= k for x, y in zip(weakest_first, strongest_first))
