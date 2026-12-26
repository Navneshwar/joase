def lamp_charge_route(changes):
    if not changes:
        return 1
    width = len(changes[0])
    need = [inf]*(width+1)
    need[width-1] = 1
    for row in reversed(changes):
        for j in range(width-1,-1,-1):
            need[j] = max(0,min(need[j],need[j+1])-row[j])
    return need[0]
