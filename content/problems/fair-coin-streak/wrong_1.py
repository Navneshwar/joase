def fair_coin_streak(flips):
    first_place = {}
    lead = best = 0
    for i, flip in enumerate(flips):
        lead += 1 if flip else -1
        if lead in first_place:
            # The same lead before and after means the run between is fair.
            best = max(best, i - first_place[lead])
        else:
            first_place[lead] = i
    return best
