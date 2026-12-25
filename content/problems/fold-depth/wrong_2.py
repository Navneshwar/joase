def fold_depth(log):
    depth = peak = 1
    for event in log:
        if event == "F":
            depth += 1
            peak = max(peak, depth)
        else:
            depth -= 1
    return peak
