def gossip_starting_points(n, tells):
    hears = {a for a, _ in tells}
    # Whoever hears it from nobody must hear it from you.
    return [friend for friend in range(n) if friend not in hears]
