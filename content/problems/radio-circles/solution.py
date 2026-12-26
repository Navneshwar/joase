def radio_circles(contact):
    n = len(contact)
    parent = list(range(n))
    def root(x):
        while x != parent[x]:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    circles = n
    for i in range(n):
        for j in range(i):
            if contact[i][j] and root(i) != root(j):
                parent[root(i)] = root(j)
                circles -= 1
    return circles
