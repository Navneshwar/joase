def three_free_changes(numbers):
    if len(numbers) <= 4:
        return 0
    numbers = sorted(numbers)
    # Change i of the smallest and 3 - i of the largest numbers.
    return min(numbers[-4 + i] - numbers[i] for i in range(3))
