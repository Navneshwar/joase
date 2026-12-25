def maximum_subarray_sum(numbers):
    best = current = numbers[0]
    for value in numbers[1:]:
        # Extend the stretch, or start again at this value.
        current = max(value, current + value)
        best = max(best, current)
    return best
