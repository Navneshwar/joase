def largest_lit_window(tower):
    heights = [0] * len(tower[0])
    best = 0
    for row in tower:
        # heights[c] counts lit windows upward from this row.
        heights = [h + 1 if lit else 0 for h, lit in zip(heights, row)]
        rising = []
        for i, height in enumerate(heights + [0]):
            start = i
            while rising and rising[-1][1] >= height:
                start, tall = rising.pop()
                best = max(best, tall * (i - start))
            rising.append((start, height))
    return best
