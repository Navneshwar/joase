def peaceful_queens(n):
    columns, falling, rising = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        ways = 0
        for col in range(n):
            # Cells on one diagonal share row - col, or row + col.
            if col in columns or row - col in falling or row + col in rising:
                continue
            columns.add(col)
            falling.add(row - col)
            rising.add(row + col)
            ways += place(row + 1)
            columns.remove(col)
            falling.remove(row - col)
            rising.remove(row + col)
        return ways

    return place(0)
