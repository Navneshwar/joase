def rewire_the_booths(n, cords):
    if len(cords) <= n-1:
        return -1
    parent = list(range(n))
    def root(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    groups = n
    for a,b in cords:
        if root(a) != root(b):
            parent[root(a)] = root(b)
            groups -= 1
    return groups - 1
