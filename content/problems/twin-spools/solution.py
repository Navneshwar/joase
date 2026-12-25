def twin_spools(red, blue):
    i = j = kits = 0
    while i < len(red) and j < len(blue):
        if red[i] == blue[j]:
            # This kit uses up both spools.
            kits += 1
            i += 1
            j += 1
        elif red[i] < blue[j]:
            # Later blue spools can only be longer.
            i += 1
        else:
            j += 1
    return kits
