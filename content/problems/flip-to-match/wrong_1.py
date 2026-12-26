def flip_to_match(a, b, goal):
    flips = 0
    while a or b or goal:
        x, y, lamp = a & 1, b & 1, goal & 1
        # On needs one switch. Off needs both switches off.
        flips += (x + y == 0) if lamp else (x or y)
        a >>= 1
        b >>= 1
        goal >>= 1
    return flips
