def bell_climbs(notes):
    rises = 0
    for index in range(0, len(notes)):
        if notes[index] > notes[index - 1]:
            rises += 1
    return rises
