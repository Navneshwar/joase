def chessboard_and_queens(board):
    def place(row, columns, down, up):
        if row == 8:
            return 1
        count = 0
        for x in range(8):
            # Queens on one diagonal share row - x or row + x.
            if board[row][x] == '*' or x in columns or row - x in down or row + x in up:
                continue
            count += place(row + 1, columns | {x}, down | {row - x}, up | {row + x})
        return count

    return place(0, frozenset(), frozenset(), frozenset())
