def ticket_seen_before(tickets):
    seen = []
    for ticket in tickets:
        if ticket in seen:
            return True
        seen.append(ticket)
    return False
