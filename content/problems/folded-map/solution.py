def folded_map(field):
    def fold(top, left, size):
        if size == 1:
            return field[top][left]
        half = size // 2
        parts = [fold(top, left, half), fold(top, left + half, half),
                 fold(top + half, left, half), fold(top + half, left + half, half)]
        # Four equal numbers make one larger square of that number.
        if parts[0] in (0, 1) and parts.count(parts[0]) == 4:
            return parts[0]
        return parts

    return fold(0, 0, len(field))
