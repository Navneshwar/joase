def sticky_keyboard(name, typed):
    i = 0
    for letter in typed:
        if i < len(name) and name[i] == letter:
            i += 1
    return i == len(name)
