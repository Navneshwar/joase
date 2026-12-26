def mop_the_floor(floor):
    height, width = len(floor), len(floor[0])
    order = []
    for total in range(height + width - 1):
        # Tiles on one diagonal have the same row + column.
        rows = range(max(0, total - width + 1), min(height, total + 1))
        line = [floor[row][total - row] for row in rows]
        order += line if total % 2 else line[::-1]
    return order
