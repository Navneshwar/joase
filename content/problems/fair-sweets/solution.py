def fair_sweets(grades):
    sweets = [1] * len(grades)
    for i in range(1, len(grades)):
        if grades[i] > grades[i - 1]:
            sweets[i] = sweets[i - 1] + 1
    for i in range(len(grades) - 2, -1, -1):
        if grades[i] > grades[i + 1]:
            # Keep what the left neighbour already demands.
            sweets[i] = max(sweets[i], sweets[i + 1] + 1)
    return sum(sweets)
