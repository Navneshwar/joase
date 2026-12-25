def stick_lengths(sticks):
    # Half the sticks are shorter and half are longer than the middle one.
    middle = sum(sticks) // len(sticks)
    return sum(abs(stick - middle) for stick in sticks)
