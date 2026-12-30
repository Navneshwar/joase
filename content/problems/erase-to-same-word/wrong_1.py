def erase_to_same_word(a, b):
    # row[j] is the number of steps for the part of a so far and the first j letters of b.
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            if x == y:
                new.append(row[j - 1])
            else:
                new.append(1 + min(row[j], new[j - 1], row[j - 1]))
        row = new
    return row[-1]
