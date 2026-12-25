def peg_tickets(log):
    tickets = []
    for event in log:
        if event == "-":
            tickets.pop()
        else:
            tickets.append(event)
    return "".join(tickets)
