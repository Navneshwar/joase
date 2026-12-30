def tens_digit_climb(houses):
    kept = []
    for i, number in enumerate(houses):
        # For i = 0 the index -1 is the last number.
        before = houses[max(i - 1, 0)]
        if number // 10 % 10 > before // 10 % 10:
            kept.append(number)
    return kept
