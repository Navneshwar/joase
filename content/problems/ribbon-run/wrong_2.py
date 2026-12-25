def ribbon_run(lengths, wanted):
    low, high = 0, len(lengths) - 1
    while low <= high:
        middle = (low + high) // 2
        if lengths[middle] == wanted:
            return [middle, middle]
        if lengths[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return [-1, -1]
