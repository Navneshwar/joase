def mixed_fridge_magnets(first, second):
    count = {}
    for letter in first:
        count[letter] = count.get(letter, 0) + 1
    for letter in second:
        if count.get(letter, 0) == 0:
            return False
        count[letter] -= 1
    # Nothing was missing, so equal lengths mean nothing is left over.
    return len(first) == len(second)
