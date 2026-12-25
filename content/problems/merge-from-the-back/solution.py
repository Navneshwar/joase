def merge_from_the_back(shelf, count, new):
    a, b = count - 1, len(new) - 1
    for place in range(len(shelf) - 1, -1, -1):
        if b < 0:
            break
        if a >= 0 and shelf[a] > new[b]:
            shelf[place] = shelf[a]
            a -= 1
        else:
            shelf[place] = new[b]
            b -= 1
    return shelf
