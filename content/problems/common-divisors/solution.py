def common_divisors(numbers):
    top = max(numbers)
    count = [0] * (top + 1)
    for number in numbers:
        count[number] += 1
    for divisor in range(top, 0, -1):
        # Two multiples in the list share this divisor.
        if sum(count[divisor::divisor]) > 1:
            return divisor
