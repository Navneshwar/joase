def courtyard_patches(tiles):
    rows, cols = len(tiles), len(tiles[0])
    answer = 0
    for row in range(rows):
        for col in range(cols):
            if tiles[row][col]:
                continue
            stack = [(row, col)]
            tiles[row][col] = 1
            enclosed = True
            while stack:
                i, j = stack.pop()
                if i in (0, rows - 1) and j in (0, cols - 1):
                    enclosed = False
                for x, y in ((i-1,j), (i+1,j), (i,j-1), (i,j+1)):
                    if 0 <= x < rows and 0 <= y < cols and tiles[x][y] == 0:
                        tiles[x][y] = 1
                        stack.append((x, y))
            answer += enclosed
    return answer
