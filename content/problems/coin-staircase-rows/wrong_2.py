def coin_staircase_rows(n):
    low, high = 0, n
    while low < high:
        rows = (low + high + 1) // 2
        # So many coins are needed for this number of rows.
        if rows * (rows + 1) // 2 <= n:
            low = rows
        else:
            high = rows - 1
    return low + 1
