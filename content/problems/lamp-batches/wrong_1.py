def lamp_batches(colors):
    batches = []
    for color in colors:
        if batches and batches[-1][0] == color:
            batches[-1][1] += 1
        else:
            batches.append([color, 0])
    return batches
