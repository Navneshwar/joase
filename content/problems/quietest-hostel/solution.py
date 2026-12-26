def quietest_hostel(n, trails, budget):
    distance = [[inf]*n for _ in range(n)]
    for i in range(n):
        distance[i][i] = 0
    for a,b,d in trails:
        distance[a][b] = distance[b][a] = min(distance[a][b],d)
    for k in range(n):
        for row in distance:
            via = row[k]
            if via <= budget:
                for j in range(n):
                    row[j] = min(row[j],via+distance[k][j])
    return min(range(n),key=lambda i: (sum(d <= budget for d in distance[i]),-i))
