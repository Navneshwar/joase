def both_awake(first, second):
    i = j = 0
    shared = []
    while i < len(first) and j < len(second):
        start = max(first[i][0], second[j][0])
        end = min(first[i][1], second[j][1])
        if start <= end:
            shared.append([start, end])
        # The one that ends first cannot meet anything later.
        if first[i][0] < second[j][0]:
            i += 1
        else:
            j += 1
    return shared
