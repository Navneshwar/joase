def folded_paper_creases(n, k):
    turned = False
    while True:
        middle = 1 << (n - 1)
        if k == middle:
            # The middle is 1, but row 1 has only a 0.
            bit = 0 if n == 1 else 1
            return str(bit ^ turned)
        if k > middle:
            # The right half is the left half backwards and turned round.
            k = 2 * middle - k
            turned = not turned
        n -= 1
