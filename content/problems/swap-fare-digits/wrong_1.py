def swap_fare_digits(fare):
    digits = list(str(fare))
    last = {digit: i for i, digit in enumerate(digits)}
    for i, digit in enumerate(digits):
        # Improve the earliest possible place using the rightmost best digit.
        for value in range(9, int(digit), -1):
            j = digits.index(str(value)) if str(value) in digits else -1
            if j > i:
                digits[i], digits[j] = digits[j], digits[i]
                return int("".join(digits))
    return fare
