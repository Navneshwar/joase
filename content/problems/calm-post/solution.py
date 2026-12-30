def calm_post(posts):
    n = len(posts)
    # lowest[i] is the smallest height from post i to the end.
    lowest = posts[:]
    for i in range(n - 2, -1, -1):
        lowest[i] = min(posts[i], lowest[i + 1])
    highest = posts[0]
    for i in range(1, n - 1):
        if highest <= posts[i] <= lowest[i + 1]:
            return posts[i]
        highest = max(highest, posts[i])
    return -1
