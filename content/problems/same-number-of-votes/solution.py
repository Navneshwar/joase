def no_two_tied(votes):
    count = {}
    for candidate in votes:
        count[candidate] = count.get(candidate, 0) + 1
    totals = list(count.values())
    # A set drops equal totals, so a tie makes it shorter.
    return len(set(totals)) == len(totals)
