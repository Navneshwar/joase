def tasting_flight(n, k):
    choices = []
    path = []
    def pick(first):
        if len(path) == k:
            choices.append(path[:])
            return
        # Leave enough higher numbers for the rest of the flight.
        last = n - (k-len(path)) + 1
        for tin in range(first,last+1):
            path.append(tin)
            pick(tin+1)
            path.pop()
    pick(1)
    return choices
