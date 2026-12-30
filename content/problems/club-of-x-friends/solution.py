def club_of_x_friends(numbers):
    low, high = 0, len(numbers)
    while low <= high:
        x = (low + high) // 2
        count = sum(number >= x for number in numbers)
        if count == x:
            return x
        # If x grows, the count can only fall.
        if count > x:
            low = x + 1
        else:
            high = x - 1
    return -1
