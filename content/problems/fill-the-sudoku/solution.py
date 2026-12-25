def fill_the_sudoku(board):
    grid = [list(row) for row in board]
    rows = [set(row) - {"."} for row in grid]
    columns = [{grid[y][x] for y in range(9)} - {"."} for x in range(9)]
    boxes = [{grid[y + a][x + b] for a in range(3) for b in range(3)} - {"."} for y in (0, 3, 6) for x in (0, 3, 6)]
    empty = [(y, x) for y in range(9) for x in range(9) if grid[y][x] == "."]

    def options(field):
        y, x = field
        return set("123456789") - rows[y] - columns[x] - boxes[y // 3 * 3 + x // 3]

    def fill():
        if not empty:
            return True
        # The field with the fewest options leaves the least to try.
        field = min(empty, key=lambda f: len(options(f)))
        y, x = field
        empty.remove(field)
        groups = (rows[y], columns[x], boxes[y // 3 * 3 + x // 3])
        for digit in options(field):
            grid[y][x] = digit
            for group in groups:
                group.add(digit)
            if fill():
                return True
            for group in groups:
                group.remove(digit)
        empty.append(field)
        return False

    fill()
    return ["".join(row) for row in grid]
