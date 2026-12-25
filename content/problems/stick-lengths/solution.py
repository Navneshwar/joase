def stick_lengths(sticks):
    # Half the sticks are shorter and half are longer than the middle one.
    middle = sorted(sticks)[len(sticks) // 2]
    return sum(abs(stick - middle) for stick in sticks)
