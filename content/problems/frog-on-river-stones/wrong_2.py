def frog_on_river_stones(stones):
    place, k = 0, 0
    while place != stones[-1]:
        for size in (k + 1, k, k - 1):
            if size > 0 and place + size in stones:
                place, k = place + size, size
                break
        else:
            return False
    return True
