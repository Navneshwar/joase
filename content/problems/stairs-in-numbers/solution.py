def stairs_in_numbers(low, high):
    stairs = []
    # Every stair is a piece of 123456789.
    for size in range(2, 10):
        for start in range(10 - size):
            number = int("123456789"[start:start + size])
            if low <= number <= high:
                stairs.append(number)
    return stairs
