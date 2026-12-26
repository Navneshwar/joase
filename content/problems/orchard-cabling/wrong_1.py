def orchard_cabling(posts):
    n = len(posts)
    used = [False] * n
    price = [inf] * n
    price[0] = 0
    total = 0
    for _ in posts:
        a = min((i for i in range(n) if not used[i]), key=price.__getitem__)
        total += price[a]
        used[a] = True
        x,y = posts[a]
        for i,(u,v) in enumerate(posts):
            price[i] = min(price[i], max(abs(x-u), abs(y-v)))
    return total
