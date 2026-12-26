def spiral_staircase(n):
    floor = [[0] * n for _ in range(n)]
    row = col = 0
    down, right = 0, 1
    for number in range(1, n * n + 1):
        floor[row][col] = number
        # The next tile is off the floor or already numbered: turn right.
        if floor[(row + down) % n][(col + right) % n]:
            down, right = right, -down
        row += down
        col += right
    return floor
