def rain_on_the_roofs(roofs):
    left, right = 0, len(roofs) - 1
    high_left = high_right = water = 0
    while left < right:
        # The lower side decides how high the water can stand there.
        if roofs[left] < roofs[right]:
            high_left = max(high_left, roofs[left])
            water += high_left - roofs[left]
            left += 1
        else:
            high_right = max(high_right, roofs[right])
            water += high_right - roofs[right]
            right -= 1
    return water
