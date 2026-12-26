def moss_on_the_wall(wall):
    height, width = len(wall), len(wall[0])
    morning = []
    for row in range(height):
        line = []
        for col in range(width):
            near = -wall[row][col]
            for i in range(max(0, row - 1), min(height, row + 2)):
                near += sum(wall[i][max(0, col - 1):col + 2])
            wall[row][col] = int(near == 3 or (near == 2 and wall[row][col] == 1))
            line.append(wall[row][col])
        morning.append(line)
    return morning
