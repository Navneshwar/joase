def peg_tickets(log):
    tickets = []
    for event in log:
        if event == "-":
            if tickets:
                tickets.pop(0)
        else:
            tickets.append(event)
    return "".join(tickets)
