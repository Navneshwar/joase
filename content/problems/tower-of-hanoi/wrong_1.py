def tower_of_hanoi(n):
    moves = []

    def shift(count, start, goal, spare):
        if count == 0:
            return
        # Clear the way, move the largest disk, put the rest on top.
        shift(count - 1, start, spare, goal)
        moves.append([start, goal])
        shift(count - 1, spare, goal, start)

    shift(n, 1, 2, 3)
    return moves
