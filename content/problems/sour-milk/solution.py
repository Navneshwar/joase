def sour_milk(bottles):
    low, high = 0, len(bottles)
    while low < high:
        middle = (low + high) // 2
        if bottles[middle] == 1:
            high = middle
        else:
            low = middle + 1
    # Ending past the last bottle means every one was fresh.
    return low if low < len(bottles) else -1
