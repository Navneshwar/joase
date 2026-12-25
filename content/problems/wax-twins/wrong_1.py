def wax_twins(marks):
    tray = []
    for seal in marks:
        if tray and tray[0] == seal:
            tray.pop()
        else:
            tray.append(seal)
    return "".join(tray)
