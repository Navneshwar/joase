def island_ferry_reach(n, ferries, start, goal):
    boss = list(range(n))
    def find(island):
        while boss[island] != island:
            boss[island] = boss[boss[island]]
            island = boss[island]
        return island
    for a, b in ferries:
        boss[find(a)] = find(b)
    return find(start) == find(goal)
