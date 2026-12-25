def subarray_divisibility(numbers):
    size = len(numbers)
    seen = {0: 1}
    total = count = 0
    for value in numbers:
        total = (total + value) % size
        count += seen.get(total, 0)
        seen[total] = seen.get(total, 0) + 1
    return count
