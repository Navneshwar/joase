def good_week_count(sales, k, goal):
    # Compare sums, so that no division is needed.
    need = k * goal
    total = sum(sales[:k])
    good = 0
    for i in range(k, len(sales)):
        total += sales[i] - sales[i - k]
        good += total >= need
    return good
