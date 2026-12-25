def subarray_sums_i(numbers, target):
    left = total = count = 0
    for right in range(len(numbers)):
        total += numbers[right]
        while total > target:
            total -= numbers[left]
            left += 1
        if total == target:
            count += 1
    return count
