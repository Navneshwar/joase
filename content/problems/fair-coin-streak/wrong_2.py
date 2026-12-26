def fair_coin_streak(flips):
    first_place = {0: -1}
    lead = best = 0
    for i, flip in enumerate(flips):
        lead += flip
        if lead in first_place:
            # The same lead before and after means the run between is fair.
            best = max(best, i - first_place[lead])
        else:
            first_place[lead] = i
    return best
