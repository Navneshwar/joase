def ships_on_the_grid(board):
    ships = 0
    for r, row in enumerate(board):
        for c, field in enumerate(row):
            # Count only the first part of a ship: nothing above and nothing on the left.
            above = r > 0 and board[r - 1][c] == "X"
            left = c > 0 and row[c - 1] == "X"
            if field == "X" and not above and not left:
                ships += 1
    return ships
