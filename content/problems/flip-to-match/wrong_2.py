def flip_to_match(a, b, goal):
    return bin((a | b) ^ goal).count("1")
