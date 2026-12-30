def next_bus_size(sizes, key):
    low, high = 0, len(sizes)
    while low < high:
        middle = (low + high) // 2
        # Equal is not enough, so also skip sizes equal to key.
        if sizes[middle] <= key:
            low = middle + 1
        else:
            high = middle
    return sizes[low] if low < len(sizes) else key
