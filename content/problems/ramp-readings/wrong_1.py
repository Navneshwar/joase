def ramp_readings(heights):
    rose = fell = False
    for i in range(1, len(heights)):
        rose |= heights[i] >= heights[i - 1]
        fell |= heights[i] < heights[i - 1]
        if rose and fell:
            return False
    return True
