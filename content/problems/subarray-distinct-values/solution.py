def subarray_distinct_values(numbers, k):
    inside = {}
    left = count = 0
    for right, value in enumerate(numbers):
        inside[value] = inside.get(value, 0) + 1
        while len(inside) > k:
            gone = numbers[left]
            inside[gone] -= 1
            if inside[gone] == 0:
                del inside[gone]
            left += 1
        # Every run that ends here and starts at left or later is fine.
        count += right - left + 1
    return count
