def first_refrain(song, line):
    # borders[i] is the longest start of line that also ends at i.
    borders, size = [0] * len(line), 0
    for i in range(1, len(line)):
        while size and line[i] != line[size]:
            size = borders[size - 1]
        size += line[i] == line[size]
        borders[i] = size
    fits = 0
    for i, letter in enumerate(song):
        while fits and letter != line[fits]:
            fits = borders[fits - 1]
        fits += letter == line[fits]
        if fits == len(line):
            return i - fits + 1
    return -1
