def wax_twins(marks):
    tray = []
    for seal in marks:
        if tray and tray[-1] == seal:
            tray.pop()
        else:
            tray.append(seal)
    return "".join(reversed(tray))
