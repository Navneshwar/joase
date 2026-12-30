def extra_ticket(first, second):
    low, high = 0, len(second) - 1
    while low < high:
        middle = (low + high) // 2
        # Up to the extra ticket both lists are the same.
        if first[middle] == second[middle]:
            low = middle + 1
        else:
            high = middle
    return low
