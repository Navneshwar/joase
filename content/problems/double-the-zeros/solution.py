def double_the_zeros(numbers):
    zeros = numbers.count(0)
    # Go from the back, so that no number is overwritten too early.
    for i in range(len(numbers) - 1, -1, -1):
        target = i + zeros
        if target < len(numbers):
            numbers[target] = numbers[i]
        if numbers[i] == 0:
            zeros -= 1
            if target - 1 < len(numbers):
                numbers[target - 1] = 0
