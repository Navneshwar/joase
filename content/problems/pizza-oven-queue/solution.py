def pizza_oven_queue(guests):
    ready = waiting = 0
    for arrival, time in guests:
        # The cook is free, or the guest has to wait first.
        ready = max(ready, arrival) + time
        waiting += ready - arrival
    return round(waiting / len(guests), 5)
