def empty_seats_last(seats):
    free = 0
    for i in range(len(seats)):
        if seats[i] != 0:
            seats[free], seats[i] = seats[i], seats[free]
            free += 1
    return seats
