def odd_neighbour_gaps(places, x, y):
    pairs = []
    for left, right in zip(places, places[1:]):
        distance = right - left
        if distance <= x or distance > y:
            pairs.append([left, right])
    return pairs
