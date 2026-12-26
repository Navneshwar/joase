def plate_dispenser(washed, taken):
    pile = []
    next_out = 0
    for plate in washed:
        pile.append(plate)
        # Take plates as soon as they are on top and wanted next.
        while pile and pile[-1] == taken[next_out]:
            pile.pop()
            next_out += 1
    return not pile
