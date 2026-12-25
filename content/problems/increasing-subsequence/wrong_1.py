def increasing_subsequence(numbers):
    # ends[i] is the smallest value that can end a rising row of i + 1 values.
    ends = []
    for value in numbers:
        place = bisect_right(ends, value)
        if place == len(ends):
            ends.append(value)
        else:
            ends[place] = value
    return len(ends)
