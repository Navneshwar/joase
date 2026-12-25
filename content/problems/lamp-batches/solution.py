def lamp_batches(colors):
    batches = []
    for color in colors:
        # Only the last batch can still grow.
        if batches and batches[-1][0] == color:
            batches[-1][1] += 1
        else:
            # A new batch already contains this lamp.
            batches.append([color, 1])
    return batches
