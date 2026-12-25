def seed_drawer(packets, wanted):
    low, high = 0, len(packets) - 1
    while low < high:
        middle = (low + high) // 2
        if packets[middle] == wanted:
            return middle
        if packets[middle] < wanted:
            low = middle + 1
        else:
            high = middle - 1
    return -1
