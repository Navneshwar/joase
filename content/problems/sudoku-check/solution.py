def sudoku_check(board):
    seen = set()
    for y in range(9):
        for x in range(9):
            digit = board[y][x]
            if digit == ".":
                continue
            marks = {("row", y, digit), ("column", x, digit), ("box", y // 3, x // 3, digit)}
            if marks & seen:
                return False
            seen |= marks
    return True
