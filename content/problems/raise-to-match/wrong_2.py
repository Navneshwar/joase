def raise_to_match(heights, soil):
    heights = sorted(heights)
    start = total = best = 0
    for end, height in enumerate(heights):
        total += height
        # Soil needed to lift the whole window to its highest pot.
        while height * (end - start + 1) - total >= soil:
            total -= heights[start]
            start += 1
        best = max(best, end - start + 1)
    return best
