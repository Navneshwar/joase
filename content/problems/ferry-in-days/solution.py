def ferry_in_time(crates, days):
    def trips(limit):
        count, load = 1, 0
        for crate in crates:
            if load + crate > limit:
                count += 1
                load = 0
            load += crate
        return count

    # The heaviest crate must fit. One trip with everything is always enough.
    low, high = max(crates), sum(crates)
    while low < high:
        middle = (low + high) // 2
        if trips(middle) <= days:
            high = middle
        else:
            low = middle + 1
    return low
