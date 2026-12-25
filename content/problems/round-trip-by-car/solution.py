def round_trip_by_car(fuel, cost):
    if sum(fuel) < sum(cost):
        return -1
    tank = start = 0
    for i in range(len(fuel)):
        tank += fuel[i] - cost[i]
        if tank < 0:
            # No station up to here can be the start.
            tank, start = 0, i + 1
    return start
