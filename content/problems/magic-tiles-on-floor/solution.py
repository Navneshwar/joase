def magic_tiles_on_floor(floor):
    def magic(r, c):
        square = [floor[r + i][c:c + 3] for i in range(3)]
        if sorted(sum(square, [])) != list(range(1, 10)):
            return False
        lines = square + [list(column) for column in zip(*square)]
        lines += [[square[i][i] for i in range(3)], [square[i][2 - i] for i in range(3)]]
        # The numbers 1 to 9 make 45, so each line must have 15.
        return all(sum(line) == 15 for line in lines)
    return sum(magic(r, c) for r in range(len(floor) - 2) for c in range(len(floor[0]) - 2))
