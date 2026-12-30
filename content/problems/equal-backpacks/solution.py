def equal_backpacks(weights, k):
    goal, rest = divmod(sum(weights), k)
    weights = sorted(weights, reverse=True)
    if rest or weights[0] > goal:
        return False
    bags = [0] * k
    def pack(i):
        if i == len(weights):
            return True
        for b in range(k):
            if bags[b] + weights[i] <= goal:
                bags[b] += weights[i]
                if pack(i + 1):
                    return True
                bags[b] -= weights[i]
            # All empty bags are alike, so trying one of them is enough.
            if bags[b] == 0:
                break
        return False
    return pack(0)
