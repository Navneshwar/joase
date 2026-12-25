def sour_milk(bottles):
    low, high = 0, len(bottles)
    while low < high:
        middle = (low + high) // 2
        if bottles[middle] == 1:
            high = middle - 1
        else:
            low = middle + 1
    return low if 0 <= low < len(bottles) else -1
