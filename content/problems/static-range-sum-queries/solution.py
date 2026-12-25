def static_range_sum_queries(numbers, queries):
    # total[i] is the sum of the first i values.
    total = [0]
    for number in numbers:
        total.append(total[-1] + number)
    return [total[b] - total[a - 1] for a, b in queries]
