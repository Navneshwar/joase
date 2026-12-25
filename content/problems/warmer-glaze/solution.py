def warmer_glaze(temps):
    gains = [0] * len(temps)
    waiting = []
    for index, temp in enumerate(temps):
        # A warmer minute may settle several earlier readings.
        while waiting and temps[waiting[-1]] < temp:
            earlier = waiting.pop()
            gains[earlier] = temp - temps[earlier]
        # This minute now needs its own later reading.
        waiting.append(index)
    return gains
