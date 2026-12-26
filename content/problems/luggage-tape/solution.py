def luggage_tape(tape):
    labels = []
    i = 0
    while i < len(tape):
        # The first # after position i ends the length.
        mark = tape.index("#", i)
        size = int(tape[i:mark])
        labels.append(tape[mark + 1:mark + 1 + size])
        i = mark + 1 + size
    return labels
