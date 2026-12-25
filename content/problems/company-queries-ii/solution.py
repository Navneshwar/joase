def company_queries_ii(bosses, queries):
    depth = [0, 0]
    boss = [0, 0] + bosses
    for worker in range(2, len(boss)):
        depth.append(depth[boss[worker]] + 1)
    answer = []
    for a, b in queries:
        while a != b:
            # Move up whoever is lower.
            if depth[a] < depth[b]:
                a, b = b, a
            a = boss[a]
        answer.append(a)
    return answer
