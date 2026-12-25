def ticket_change(notes):
    fives = tens = 0
    for note in notes:
        if note == 5:
            fives += 1
        elif note == 10:
            fives, tens = fives - 1, tens + 1
        else:
            fives -= 3
        if fives < 0:
            return False
    return True
