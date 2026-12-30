def ribbon_reversals(pattern, ribbon):
    # Reversing two neighbors lets us make any permutation.
    return collections.Counter(pattern) == collections.Counter(ribbon)
