def lift_all_but_one(heights):
    # Lifting all but one is the same as lowering that one.
    lowest = min(heights)
    return sum(max(heights) - height for height in heights)
