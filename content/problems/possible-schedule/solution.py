def possible_schedule(n, rules):
    after = [[] for _ in range(n)]
    missing = [0] * n
    for a, b in rules:
        after[b].append(a)
        missing[a] += 1
    ready = [course for course in range(n) if missing[course] == 0]
    done = 0
    while ready:
        course = ready.pop()
        done += 1
        for other in after[course]:
            missing[other] -= 1
            if missing[other] == 0:
                ready.append(other)
    return done == n
