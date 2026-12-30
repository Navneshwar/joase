def group_photo_hats(numbers, k):
    return sum(max(numbers[i:i + k]) * len(numbers[i:i + k]) for i in range(0, len(numbers), k))
