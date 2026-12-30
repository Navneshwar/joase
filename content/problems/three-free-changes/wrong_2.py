def three_free_changes(numbers):
    numbers = sorted(numbers)
    return numbers[-4] - numbers[0] if len(numbers) > 4 else 0
