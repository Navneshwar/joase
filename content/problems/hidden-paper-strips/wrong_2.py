def hidden_paper_strips(strips):
    visible = farthest = 0
    # With the same start, the longer strip comes first.
    for start, end in sorted(strips, key=lambda s: (s[0], -s[1])):
        if end >= farthest:
            visible += 1
            farthest = end
    return visible
