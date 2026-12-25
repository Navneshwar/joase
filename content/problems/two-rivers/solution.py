def two_rivers(land):
    height, width = len(land), len(land[0])

    def uphill(start):
        # Walk from the river against the water.
        seen, todo = set(start), list(start)
        while todo:
            y, x = todo.pop()
            for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= a < height and 0 <= b < width and (a, b) not in seen and land[a][b] >= land[y][x]:
                    seen.add((a, b))
                    todo.append((a, b))
        return seen

    west = uphill([(0, x) for x in range(width)] + [(y, 0) for y in range(1, height)])
    east = uphill([(height - 1, x) for x in range(width)] + [(y, width - 1) for y in range(height - 1)])
    return [list(field) for field in sorted(west & east)]
