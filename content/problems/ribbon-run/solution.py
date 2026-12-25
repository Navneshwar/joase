def ribbon_run(lengths, wanted):
    def shorter_than(value):
        low, high = 0, len(lengths)
        while low < high:
            middle = (low + high) // 2
            if lengths[middle] < value:
                low = middle + 1
            else:
                high = middle
        return low

    first = shorter_than(wanted)
    # The next bigger length starts right after the last wanted ribbon.
    after = shorter_than(wanted + 1)
    return [first, after - 1] if first < after else [-1, -1]
