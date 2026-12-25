def warmer_glaze(temps):
    gains = [0] * len(temps)
    waiting = []
    for index, temp in enumerate(temps):
        while waiting and temps[waiting[-1]] <= temp:
            earlier = waiting.pop()
            gains[earlier] = temp - temps[earlier]
        waiting.append(index)
    return gains
