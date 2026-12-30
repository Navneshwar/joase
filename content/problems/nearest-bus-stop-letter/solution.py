def nearest_bus_stop_letter(text, letter):
    n = len(text)
    distance = [inf] * n
    for order in (range(n), range(n - 1, -1, -1)):
        last = inf
        for i in order:
            # Count the steps since the letter was seen last.
            last = 0 if text[i] == letter else last + 1
            distance[i] = min(distance[i], last)
    return distance
