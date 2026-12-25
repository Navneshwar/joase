def strongest_product(numbers):
    best = high = low = numbers[0]
    for number in numbers[1:]:
        # A negative number turns the lowest product into the highest.
        options = (number, high * number, low * number)
        high, low = max(options), min(options)
        best = max(best, high)
    return best
