def odometer_click(digits):
    digits = digits[:]
    for i in range(len(digits) - 1, -1, -1):
        if digits[i] < 9:
            digits[i] += 1
            return digits
        # A 9 turns to 0 and the next wheel on the left moves.
        digits[i] = 0
    return [1] + digits
