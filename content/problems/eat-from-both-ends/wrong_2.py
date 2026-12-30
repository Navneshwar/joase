def eat_from_both_ends(numbers, x):
    i, j, steps = 0, len(numbers) - 1, 0
    while x > 0 and i <= j:
        if numbers[i] > numbers[j]:
            x -= numbers[i]
            i += 1
        else:
            x -= numbers[j]
            j -= 1
        steps += 1
    return steps if x == 0 else -1
