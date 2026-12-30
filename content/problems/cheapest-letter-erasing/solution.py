def cheapest_letter_erasing(a, b):
    # row[j] is the cost to match the part of a so far with the first j letters of b.
    row = [0]
    for y in b:
        row.append(row[-1] + ord(y))
    for x in a:
        new = [row[0] + ord(x)]
        for j, y in enumerate(b, 1):
            if x == y:
                new.append(row[j - 1])
            else:
                new.append(min(row[j] + ord(x), new[-1] + ord(y)))
        row = new
    return row[-1]
