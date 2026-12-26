def popping_row(row, k):
    groups = []
    for bubble in row:
        if groups and groups[-1][0] == bubble:
            groups[-1][1] += 1
        else:
            groups.append([bubble, 1])
        # When a group pops, its neighbours meet on the stack by themselves.
        if groups[-1][1] == k:
            groups.pop()
    return "".join(bubble * count for bubble, count in groups)
