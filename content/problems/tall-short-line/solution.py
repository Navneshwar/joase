def tall_short_line(heights):
    heights.sort()
    big = heights[-1] + 1
    low, high = 0, len(heights) - 1
    for i in range(len(heights)):
        if i % 2 == 0:
            source, high = high, high - 1
        else:
            source, low = low, low + 1
        # Keep the old value as the remainder and the new one as the multiple.
        heights[i] += heights[source] % big * big
    for i in range(len(heights)):
        heights[i] //= big
