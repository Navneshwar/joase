def round_table(ages):
    size = len(ages)
    older = [-1] * size
    waiting = []
    # Go round twice, so guests at the end can look past the start.
    for i in range(2 * size):
        age = ages[i % size]
        while waiting and ages[waiting[-1]] <= age:
            older[waiting.pop()] = age
        if i < size:
            waiting.append(i)
    return older
