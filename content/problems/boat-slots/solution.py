def boat_slots(loads, limit):
    weights = sorted(loads)
    light = 0
    heavy = len(weights) - 1
    boats = 0
    while light <= heavy:
        # If the lightest cannot share, nobody else can.
        if light < heavy and weights[light] + weights[heavy] <= limit:
            light += 1
        # The heaviest remaining parcel always leaves.
        heavy -= 1
        boats += 1
    return boats
