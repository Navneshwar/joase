def quilt_inserts(strip):
    n = len(strip)
    cost = [0] * n
    for left in range(n - 2, -1, -1):
        diagonal = 0
        for right in range(left + 1, n):
            old = cost[right]
            if strip[left] == strip[right]:
                cost[right] = diagonal
            else:
                # Add a mate for either end and finish the shorter interval.
                cost[right] = 1 + min(cost[right], cost[right - 1])
            diagonal = old
    return cost[-1]
