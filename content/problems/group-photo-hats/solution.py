def group_photo_hats(numbers, k):
    # best[i] is the largest sum for the first i numbers.
    best = [0] * (len(numbers) + 1)
    for end in range(1, len(numbers) + 1):
        largest = 0
        for size in range(1, min(k, end) + 1):
            largest = max(largest, numbers[end - size])
            best[end] = max(best[end], best[end - size] + largest * size)
    return best[-1]
