def marquee_orders(tiles):
    counts = Counter(tiles)
    rows = []
    path = []
    def fill():
        if len(path) == len(tiles):
            rows.append(path[:])
            return
        for value in counts:
            if value not in path:
                counts[value] -= 1
                path.append(value)
                fill()
                path.pop()
                counts[value] += 1
    fill()
    return rows
