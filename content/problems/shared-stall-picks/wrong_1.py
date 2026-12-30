def shared_stall_picks(first, second):
    position = {name: i for i, name in enumerate(first)}
    best = len(first) + len(second)
    picks = []
    for j, name in enumerate(second):
        if name in position:
            score = j + position[name]
            if score < best:
                best = score
                picks = picks
            if score == best:
                picks.append(name)
    return picks
