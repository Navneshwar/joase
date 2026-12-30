def sort_by_hand(numbers):
    if len(numbers) < 2:
        return numbers
    middle = len(numbers) // 2
    left, right = sort_by_hand(numbers[:middle]), sort_by_hand(numbers[middle:])
    # Merge two sorted halves: always take the smaller front number.
    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged + left[i:] + right[j:]
