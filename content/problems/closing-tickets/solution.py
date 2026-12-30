def closing_tickets(tickets):
    # After giving the other clerk a multiple of four, answer each move with its complement to four.
    return tickets % 4 != 0
