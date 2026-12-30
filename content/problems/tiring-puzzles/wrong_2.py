def tiring_puzzles(puzzles):
    i = total = 0
    while i < len(puzzles):
        total += puzzles[i][0]
        i += puzzles[i][1] + 1
    return total
