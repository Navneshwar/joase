def chairs_for_singers(chairs, singers):
    # From left to right, the first singer takes the first chair.
    return sum(abs(chair - singer) for chair, singer in zip(sorted(chairs), sorted(singers)))
