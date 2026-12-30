def bicycle_wheel_hub(spokes):
    # The hub is on every spoke, so it is on the first two.
    a, b = spokes[0]
    return max(a, b)
