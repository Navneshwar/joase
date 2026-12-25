def bell_climbs(notes):
    rises = 0
    # Index one is the first pitch with a previous pitch.
    for index in range(1, len(notes)):
        # A repeated pitch stays level.
        if notes[index] > notes[index - 1]:
            rises += 1
    return rises
