def ticket_seen_before(tickets):
    return any(a == b for a, b in zip(tickets, tickets[1:]))
