def middle_of_two_lists(first, second):
    if len(first) > len(second):
        first, second = second, first
    half = (len(first) + len(second) + 1) // 2
    low, high = 0, len(first)
    while True:
        # Take a from the first list and b from the second for the left half.
        a = (low + high) // 2
        b = half - a
        left_a = first[a - 1] if a else -inf
        right_a = first[a] if a < len(first) else inf
        left_b = second[b - 1] if b else -inf
        right_b = second[b] if b < len(second) else inf
        if left_a > right_b:
            high = a - 1
        elif left_b > right_a:
            low = a + 1
        elif (len(first) + len(second)) % 2:
            return float(min(right_a, right_b))
        else:
            return (max(left_a, left_b) + min(right_a, right_b)) / 2
