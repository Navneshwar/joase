def extra_ticket(first, second):
    return next(i for i in range(len(second)) if first[i] != second[i]) if first[:-1] != second else len(second) - 1
