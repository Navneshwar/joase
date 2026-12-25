def road_reparation(n, roads):
    parent = list(range(n + 1))

    def leader(city):
        while parent[city] != city:
            parent[city] = parent[parent[city]]
            city = parent[city]
        return city

    total, joined = 0, 1
    for a, b, cost in sorted(roads, key=lambda road: road[2]):
        a, b = leader(a), leader(b)
        # Skip a road inside a group: it connects nothing new.
        if a != b:
            parent[a] = b
            total += cost
            joined += 1
    return total if joined == n else -1
