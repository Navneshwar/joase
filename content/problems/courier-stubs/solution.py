def courier_stubs(stubs, start):
    outgoing = defaultdict(list)
    for a,b in sorted(stubs,reverse=True):
        outgoing[a].append(b)
    stack = [start]
    reverse_trip = []
    while stack:
        a = stack[-1]
        if outgoing[a]:
            stack.append(outgoing[a].pop())
        else:
            # Fix the end of a trail when no departures remain.
            reverse_trip.append(stack.pop())
    return reverse_trip[::-1]
