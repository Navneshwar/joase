def ribbon_trimmings(printwork, k):
    n = len(printwork)
    cost = [0] * n
    for left in range(n - 2, -1, -1):
        inner = 0
        for right in range(left + 1, n):
            below = cost[right]
            if printwork[left] == printwork[right]:
                cost[right] = inner
            else:
                cost[right] = 1 + min(below, cost[right - 1])
            # The previous row supplies the inner interval for the next pair.
            inner = below
    return cost[-1] <= k
