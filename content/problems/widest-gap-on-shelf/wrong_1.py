def widest_gap_on_shelf(numbers):
    return max((abs(b - a) for a, b in zip(numbers, numbers[1:])), default=0)
