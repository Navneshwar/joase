def fold_depth(log):
    depth = peak = 0
    for event in log:
        if event == "F":
            # Each open fold adds a layer around the next one.
            depth += 1
            peak = max(peak, depth)
        else:
            # The input guarantees a layer to unfold.
            depth -= 1
    return peak
