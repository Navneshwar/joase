def increasing_array(numbers):
    moves = highest = 0
    for number in numbers:
        highest = max(highest, number)
        # Raise this number to the highest one before it.
        moves += highest - number
    return moves
