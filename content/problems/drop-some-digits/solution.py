def drop_some_digits(number, k):
    kept = []
    for digit in number:
        # A larger digit in front of a smaller one costs the most.
        while k and kept and kept[-1] > digit:
            kept.pop()
            k -= 1
        kept.append(digit)
    if k:
        kept = kept[:-k]
    return "".join(kept).lstrip("0") or "0"
