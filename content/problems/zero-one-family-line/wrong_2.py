def zero_one_family_line(n, k):
    if n == 1:
        return 0
    parent = zero_one_family_line(n - 1, max(1, k // 2))
    # The first child is like the parent, the second one is the opposite.
    return parent if k % 2 == 1 else 1 - parent
