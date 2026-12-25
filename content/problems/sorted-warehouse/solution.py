def sorted_warehouse(shelves, code):
    width = len(shelves[0])
    low, high = 0, len(shelves) * width - 1
    while low <= high:
        middle = (low + high) // 2
        # One long list, folded into rows.
        value = shelves[middle // width][middle % width]
        if value == code:
            return True
        if value < code:
            low = middle + 1
        else:
            high = middle - 1
    return False
