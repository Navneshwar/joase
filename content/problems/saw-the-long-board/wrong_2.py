def saw_the_long_board(n, marks):
    pieces, total = [0, n], 0
    for mark in marks:
        i = bisect_left(pieces, mark)
        total += pieces[i] - pieces[i - 1]
        pieces.insert(i, mark)
    return total
