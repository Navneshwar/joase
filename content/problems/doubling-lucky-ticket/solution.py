def doubling_lucky_ticket(tickets, start):
    known = set(tickets)
    while start in known:
        start *= 2
    return start
