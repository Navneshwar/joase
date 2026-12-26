def rearrange_the_sign(first, second):
    a, b = Counter(first), Counter(second)
    # Moves never bring in a new letter. They only pass the counts around.
    return a.keys() == b.keys() and sorted(a.values()) == sorted(b.values())
