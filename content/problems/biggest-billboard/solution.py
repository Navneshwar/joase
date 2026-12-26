def biggest_billboard(houses):
    best = 0
    rising = []
    for i, height in enumerate(houses + [0]):
        start = i
        while rising and rising[-1][1] >= height:
            # This house ends here: no board of its height goes further.
            start, tall = rising.pop()
            best = max(best, tall * (i - start))
        # A lower board may reach back over the taller houses.
        rising.append((start, height))
    return best
