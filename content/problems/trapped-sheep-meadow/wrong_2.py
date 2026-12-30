def trapped_sheep_meadow(land):
    return sum(sum(row[1:-1]) for row in land[1:-1])
