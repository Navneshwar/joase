def taller_to_the_right(asked, row):
    taller = {}
    waiting = []
    for height in row:
        # Everyone smaller has just found the first taller child.
        while waiting and waiting[-1] < height:
            taller[waiting.pop()] = height
        waiting.append(height)
    return [taller.get(height, -1) for height in asked]
