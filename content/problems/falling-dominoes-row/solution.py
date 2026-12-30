def falling_dominoes_row(row):
    # A pushed domino on each side makes the ends like the middle.
    row = "L" + row + "R"
    result = []
    left = 0
    for right in range(1, len(row)):
        if row[right] == ".":
            continue
        gap = right - left - 1
        if left > 0:
            result.append(row[left])
        if row[left] == row[right]:
            result.append(row[left] * gap)
        elif row[left] == "R":
            result.append("R" * (gap // 2) + "." * (gap % 2) + "L" * (gap // 2))
        else:
            result.append("." * gap)
        left = right
    return "".join(result)
