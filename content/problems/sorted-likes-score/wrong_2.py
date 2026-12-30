def sorted_likes_score(likes):
    n = len(likes)
    low, high = 0, n
    while low < high:
        middle = (low + high) // 2
        # From here on there are n - middle songs.
        if likes[middle] >= n - middle:
            high = middle
        else:
            low = middle + 1
    return likes[low] if low < n else 0
