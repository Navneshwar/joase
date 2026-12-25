def zero_trio(numbers):
    numbers.sort()
    trios = []
    for i in range(len(numbers) - 2):
        if i and numbers[i] == numbers[i - 1]:
            continue
        low, high = i + 1, len(numbers) - 1
        while low < high:
            total = numbers[i] + numbers[low] + numbers[high]
            if total < 0:
                low += 1
            elif total > 0:
                high -= 1
            else:
                trios.append([numbers[i], numbers[low], numbers[high]])
                low += 1
                # Skip equal values, or the same trio comes again.
                while low < high and numbers[low] == numbers[low - 1]:
                    low += 1
    return trios
