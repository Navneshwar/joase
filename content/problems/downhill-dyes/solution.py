def downhill_dyes(dyes):
    if not dyes:
        return 0
    costs = dyes[0][:]
    for row in dyes[1:]:
        costs = [v+min(costs[max(0,j-1):j+2]) for j,v in enumerate(row)]
    return min(costs)
