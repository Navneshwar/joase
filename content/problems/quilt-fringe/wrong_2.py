def quilt_fringe(strip):
    left = 0
    right = len(strip) - 1
    while left <= right and strip[left] == ".":
        left += 1
    while left <= right and strip[right] == ".":
        right -= 1
    return strip[left:right + 1].replace(".", "")
