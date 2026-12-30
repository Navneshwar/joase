def height_gap_pairs(heights, gap):
    counts = collections.Counter(heights)
    if gap == 0:
        return sum(count >= 2 for count in counts.values())
    return sum(height + gap in counts for height in counts)
