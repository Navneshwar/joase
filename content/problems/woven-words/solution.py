def woven_words(first, second, mixed):
    if len(first) + len(second) != len(mixed):
        return False
    # fits[j]: the letters so far use i from the first text and j from the second.
    fits = [False] * (len(second) + 1)
    for i in range(len(first) + 1):
        for j in range(len(second) + 1):
            if i == j == 0:
                fits[j] = True
                continue
            from_first = i > 0 and fits[j] and first[i - 1] == mixed[i + j - 1]
            from_second = j > 0 and fits[j - 1] and second[j - 1] == mixed[i + j - 1]
            fits[j] = from_first or from_second
    return fits[-1]
