def lift_all_but_one(heights):
    # Lifting all but one is the same as lowering that one.
    lowest = min(heights)
    return sum(height - lowest for height in heights)
