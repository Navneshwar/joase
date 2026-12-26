def only_small_factors(teeth):
    if teeth <= 0:
        return False
    for factor in (2, 3, 5):
        while teeth % factor == 0:
            teeth //= factor
    return teeth == 1
