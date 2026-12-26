def room_for_roses(pots, more):
    pots = [0] + pots + [0]
    for i in range(1, len(pots) - 1):
        if pots[i - 1] == pots[i] == pots[i + 1] == 0:
            pots[i] = 1
            more -= 1
    return more <= 0
