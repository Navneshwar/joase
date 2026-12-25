def quilt_fringe(strip):
    left = 0
    right = len(strip) - 1
    # Stop scanning when the bare edges meet.
    while left <= right and strip[left] == ".":
        left += 1
    while left <= right and strip[right] == ".":
        right -= 1
    # Slices stop just before their end index.
    return strip[left:right + 1]
