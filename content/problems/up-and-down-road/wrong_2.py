def up_and_down_road(heights):
    up = down = 1
    for before, now in zip(heights, heights[1:]):
        if now > before:
            # A step up can follow the best road that ended going down.
            up = down + 1
        else:
            down = up + 1
    return max(up, down)
