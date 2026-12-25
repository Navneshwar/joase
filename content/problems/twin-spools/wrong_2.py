def twin_spools(red, blue):
    i = j = kits = 0
    while i + 1 < len(red) and j < len(blue):
        if red[i] == blue[j]:
            kits += 1
            i += 1
            j += 1
        elif red[i] < blue[j]:
            i += 1
        else:
            j += 1
    return kits
