def same_melody_part(a, b):
    best = 0
    # row[j] is the length of the common piece that ends at the current note of a and note j of b.
    row = [0] * (len(b) + 1)
    for note in a:
        new_row = [0]
        for j, other in enumerate(b):
            new_row.append(row[j] + 1 if note == other else max(row[j + 1], new_row[j]))
        best = max(best, max(new_row))
        row = new_row
    return best
