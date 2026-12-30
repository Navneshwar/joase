def digit_twin_tickets(tickets):
    largest = {}
    best = -1
    for number in tickets:
        key = sum(int(digit) for digit in str(number))
        if key in largest:
            best = max(best, largest[key] + number)
        # Only the largest ticket of each digit sum can help later.
        largest[key] = max(largest.get(key, 0), number)
    return best
