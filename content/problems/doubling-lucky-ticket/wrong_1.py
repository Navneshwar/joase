def doubling_lucky_ticket(tickets, start):
    known = set(tickets)
    if start in known:
        start *= 2
    return start
