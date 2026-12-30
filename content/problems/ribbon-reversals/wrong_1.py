def ribbon_reversals(pattern, ribbon):
    # Reversing two neighbors lets us make any permutation.
    return set(pattern) == set(ribbon)
