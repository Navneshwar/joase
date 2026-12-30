def gossip_starting_points(n, tells):
    hears = {b for _, b in tells}
    # Whoever hears it from nobody must hear it from you.
    return [friend for friend in range(1, n) if friend not in hears]
