def frost_or_warm_days(temperatures):
    def first(limit):
        # The first place with a value of at least limit.
        low, high = 0, len(temperatures)
        while low < high:
            middle = (low + high) // 2
            if temperatures[middle] < limit:
                low = middle + 1
            else:
                high = middle
        return low
    return min(first(0), len(temperatures) - first(1))
