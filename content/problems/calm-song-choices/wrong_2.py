def calm_song_choices(volumes, limit):
    mod = 1000000007
    volumes = sorted(volumes)
    left, right, total = 0, len(volumes) - 1, 0
    while left <= right:
        if volumes[left] + volumes[right] <= limit:
            # The quietest song is fixed. Each of the others may come or not.
            total = (total + pow(2, right - left + 1, mod)) % mod
            left += 1
        else:
            right -= 1
    return total
