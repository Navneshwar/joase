def half_the_sweets(sweets):
    kinds = len(set(sweets))
    # You cannot eat more kinds than sweets.
    return len(sweets) // 2
