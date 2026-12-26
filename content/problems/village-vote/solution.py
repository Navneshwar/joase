def village_vote(row):
    size = len(row)
    a = deque(i for i, c in enumerate(row) if c == "A")
    b = deque(i for i, c in enumerate(row) if c == "B")
    while a and b:
        first, second = a.popleft(), b.popleft()
        # The earlier one speaks, sends the other home and waits for the next round.
        if first < second:
            a.append(first + size)
        else:
            b.append(second + size)
    return "A" if a else "B"
