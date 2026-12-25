def queue_place(heights, newcomer):
    low, high = 0, len(heights)
    while low < high:
        middle = (low + high) // 2
        if heights[middle] <= newcomer:
            low = middle + 1
        else:
            high = middle
    return low
