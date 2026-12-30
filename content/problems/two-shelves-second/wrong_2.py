def two_shelves_second(weights):
    return sorted(weights[::2])[1] + sorted(weights[1::2])[1]
