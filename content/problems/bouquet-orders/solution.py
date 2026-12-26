def bouquet_orders(opens, bouquets, size):
    if bouquets * size > len(opens):
        return -1

    def ready(day):
        made = run = 0
        for opened in opens:
            run = run + 1 if opened <= day else 0
            if run == size:
                made += 1
                run = 0
        return made >= bouquets

    low, high = min(opens), max(opens)
    while low < high:
        middle = (low + high) // 2
        if ready(middle):
            high = middle
        else:
            low = middle + 1
    return low
