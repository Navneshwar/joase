def green_light_game(board):
    rows, columns = len(board), len(board[0])
    seen = set()
    groups = []
    for start in product(range(rows), range(columns)):
        if start in seen or board[start[0]][start[1]] == 0:
            continue
        seen.add(start)
        stack, size = [start], 0
        while stack:
            r, c = stack.pop()
            size += 1
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < rows and 0 <= b < columns and board[a][b] == 1 and (a, b) not in seen:
                    seen.add((a, b))
                    stack.append((a, b))
        groups.append(size)
    # The second player gets every second group, from the largest down.
    groups.sort(reverse=True)
    return sum(groups[1::2])
