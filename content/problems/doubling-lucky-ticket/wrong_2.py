def doubling_lucky_ticket(tickets, start):
    for ticket in tickets:
        if ticket == start:
            start *= 2
    return start
