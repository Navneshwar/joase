def peg_tickets(log):
    tickets = []
    for event in log:
        if event == "-":
            # An empty peg has nothing to lift off.
            if tickets:
                tickets.pop()
        else:
            tickets.append(event)
    # The first ticket in the list is the oldest survivor.
    return "".join(tickets)
