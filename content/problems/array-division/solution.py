def array_division(numbers, k):
    def parts(limit):
        count, total = 1, 0
        for value in numbers:
            if total + value > limit:
                count += 1
                total = 0
            total += value
        return count

    low, high = max(numbers), sum(numbers)
    while low < high:
        limit = (low + high) // 2
        if parts(limit) <= k:
            high = limit
        else:
            low = limit + 1
    return low
