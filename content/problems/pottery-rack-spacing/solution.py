def pottery_rack_spacing(marks):
    ordered = sorted(marks)
    gap = ordered[1] - ordered[0]
    return all(right - left == gap for left, right in zip(ordered, ordered[1:]))
