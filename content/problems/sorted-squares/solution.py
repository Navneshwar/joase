def sorted_squares(numbers):
    left, right = 0, len(numbers) - 1
    squares = [0] * len(numbers)
    for place in range(len(numbers) - 1, -1, -1):
        # The largest square is at one of the two ends.
        if abs(numbers[left]) > abs(numbers[right]):
            squares[place] = numbers[left] ** 2
            left += 1
        else:
            squares[place] = numbers[right] ** 2
            right -= 1
    return squares
