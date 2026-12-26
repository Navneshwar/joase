def stamp_and_repeat(border):
    # A repeating text appears inside its own double, away from both ends.
    return border in (border + border)[1:-1]
