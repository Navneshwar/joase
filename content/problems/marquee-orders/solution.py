def marquee_orders(tiles):
    counts = Counter(tiles)
    rows = []
    path = []
    def fill():
        if len(path) == len(tiles):
            rows.append(path[:])
            return
        for value in counts:
            if counts[value]:
                counts[value] -= 1
                path.append(value)
                fill()
                path.pop()
                counts[value] += 1
    fill()
    return rows
