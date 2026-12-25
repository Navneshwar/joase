def restaurant_customers(visits):
    leaving = []
    most = 0
    for arrival, departure in sorted(visits):
        # Everyone who left before this arrival is gone.
        while leaving and leaving[0] < arrival:
            heappop(leaving)
        heappush(leaving, departure)
        most = max(most, len(leaving))
    return most
