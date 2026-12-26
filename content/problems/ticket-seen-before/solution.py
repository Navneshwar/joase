def ticket_seen_before(tickets):
    seen = set()
    for ticket in tickets:
        if ticket in seen:
            return True
        seen.add(ticket)
    return False
