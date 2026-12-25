def sleeve_seams(log):
    opened = []
    for index, color in enumerate(log):
        if color.islower():
            opened.append(color)
        else:
            if not opened or opened[-1] != color.lower():
                return index
            opened.pop()
    return -1
