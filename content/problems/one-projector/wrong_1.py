def one_projector(lessons):
    kept = 0
    free_from = -inf
    # The lesson that ends first leaves the most room for the others.
    for start, end in sorted(lessons):
        if start >= free_from:
            kept += 1
            free_from = end
    return len(lessons) - kept
