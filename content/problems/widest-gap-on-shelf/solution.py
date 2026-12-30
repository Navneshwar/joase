def widest_gap_on_shelf(numbers):
    low, high = min(numbers), max(numbers)
    if low == high:
        return 0
    # With this width, the largest gap can never lie inside one bucket.
    width = max(1, (high - low) // (len(numbers) - 1))
    buckets = {}
    for number in numbers:
        i = (number - low) // width
        a, b = buckets.get(i, (number, number))
        buckets[i] = min(a, number), max(b, number)
    widest, before = 0, low
    for i in sorted(buckets):
        a, b = buckets[i]
        widest = max(widest, a - before)
        before = b
    return widest
