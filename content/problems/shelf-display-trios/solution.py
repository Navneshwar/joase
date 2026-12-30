def shelf_display_trios(heights):
    total = 0
    for middle, height in enumerate(heights):
        shorter_left = sum(heights[i] < height for i in range(middle))
        shorter_right = sum(heights[i] < height for i in range(middle + 1, len(heights)))
        taller_left = middle - shorter_left
        taller_right = len(heights) - middle - 1 - shorter_right
        # Each left choice pairs with every compatible right choice.
        total += shorter_left * taller_right + taller_left * shorter_right
    return total
