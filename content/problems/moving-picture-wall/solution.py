def moving_picture_wall(wall, k):
    rows, columns = len(wall), len(wall[0])
    line = [picture for row in wall for picture in row]
    k %= len(line)
    # The last k pictures come to the front.
    line = line[len(line) - k:] + line[:len(line) - k]
    return [line[i * columns:(i + 1) * columns] for i in range(rows)]
