def sticky_keyboard(name, typed):
    i = 0
    for j in range(len(typed)):
        if i < len(name) and name[i] == typed[j]:
            i += 1
        # An extra letter is fine only if it repeats the one before it.
        elif j == 0 or typed[j] != typed[j - 1]:
            return False
    return i == len(name)
