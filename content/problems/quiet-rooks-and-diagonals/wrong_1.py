def quiet_rooks_and_diagonals(n):
    panels = []
    columns,down,up = set(),set(),set()
    path = []
    def place(row):
        if row == n:
            panels.append(path[:])
            return
        for col in range(n):
            if col in columns or row-col in down or -(row+col+1) in up:
                continue
            path.append(col)
            columns.add(col)
            down.add(row-col)
            up.add(row+col)
            place(row+1)
            columns.remove(col)
            down.remove(row-col)
            up.remove(row+col)
            path.pop()
    place(0)
    return panels
