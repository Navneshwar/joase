def garden_hoses(n, hoses):
    # Joining n taps without a ring takes exactly n - 1 hoses.
    if len(hoses) != n - 1:
        return False
    leader = list(range(n))

    def find(tap):
        while leader[tap] != tap:
            leader[tap] = leader[leader[tap]]
            tap = leader[tap]
        return tap

    for a, b in hoses:
        first, second = find(a), find(b)
        if first == second:
            return False
        leader[first] = second
    return True
