def luggage_tape(tape):
    return [part.rstrip("0123456789") for part in tape.split("#")[1:]]
