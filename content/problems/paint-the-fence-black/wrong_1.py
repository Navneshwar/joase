def paint_the_fence_black(fence, k):
    white = fence[:k].count("W")
    fewest = white
    for i in range(k, len(fence) - 1):
        # One board enters the window, one leaves it.
        white += (fence[i] == "W") - (fence[i - k] == "W")
        fewest = min(fewest, white)
    return fewest
