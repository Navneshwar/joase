def spreading_rust(plates):
    height, width = len(plates), len(plates[0])
    rusty = [(y, x) for y in range(height) for x in range(width) if plates[y][x] == 2]
    clean = sum(row.count(1) for row in plates)
    days = 0
    while rusty and clean:
        days += 1
        fresh = []
        for y, x in rusty:
            for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= a < height and 0 <= b < width and plates[a][b] == 1:
                    plates[a][b] = 2
                    clean -= 1
                    fresh.append((a, b))
        # Tomorrow only the plates of today spread the rust.
        rusty = fresh
    return -1 if clean else days
