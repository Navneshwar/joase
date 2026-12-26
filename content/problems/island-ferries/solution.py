def island_ferries(n, ferries):
    leader = list(range(n))

    def find(island):
        while leader[island] != island:
            # Shorten the way for the next search.
            leader[island] = leader[leader[island]]
            island = leader[island]
        return island

    groups = n
    for a, b in ferries:
        first, second = find(a), find(b)
        if first != second:
            leader[first] = second
            groups -= 1
    return groups
