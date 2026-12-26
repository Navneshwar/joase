def ferry_seat_check(groups, seats):
    changes = Counter()
    for people,board,leave in groups:
        changes[board] += people
        changes[leave] -= people
    load = 0
    for stop in sorted(changes):
        load += changes[stop]
        if load>=seats:
            return False
    return True
