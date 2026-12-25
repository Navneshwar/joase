def road_construction(n, roads):
    parent = list(range(n + 1))
    size = [1] * (n + 1)

    def leader(city):
        while parent[city] != city:
            parent[city] = parent[parent[city]]
            city = parent[city]
        return city

    groups, largest, answer = n, 1, []
    for a, b in roads:
        a, b = leader(a), leader(b)
        if a != b:
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]
            groups -= 1
            largest = max(largest, size[a])
        answer.append([groups, largest])
    return answer
